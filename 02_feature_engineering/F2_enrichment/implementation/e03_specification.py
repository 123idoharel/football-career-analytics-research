# -*- coding: utf-8 -*-
"""
SHARED ENRICHED INFRASTRUCTURE - input specification and field-role registry.

Writes INPUT_SPECIFICATION.json (the five classes per cell) and FIELD_ROLE_REGISTRY.csv
(every column of every cell, with its role). Asserts zero unclassified columns.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import re
import json
import pandas as pd

BASE = os.path.abspath('.')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
FROZ = os.path.join(STG, 'data')
ROOT = os.path.join(STG, 'enriched')
DOUT = os.path.join(ROOT, 'data')

POS = ['GK', 'DEF', 'MID', 'FWD']
CLS = ['classification_A', 'classification_B']
FAM = CLS + ['market_value', 'destination_performance']
INJ = ['inj_count', 'inj_days_out', 'inj_max_days']
TMF = ['tm_prior_move_count', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
       'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date']
SLOTRE = re.compile(r'^(.*)_s([1-5])$')

MET = {}
for pos in POS:
    c = list(pd.read_parquet(os.path.join(FROZ, 'classification_A',
                                          '%s_single.parquet' % pos)).columns)
    MET[pos] = sorted(x[6:] for x in c if x.startswith('avail_'))

# ---------------------------------------------------------------- the economic pair per objective
def econ(fam, slot=None):
    """(season_start_value, end_of_period_value) for this objective and slot."""
    if fam in CLS:
        a, b = 'mv_start_eur', 'mv_end_eur'
        return (a if slot is None else a + '_s%d' % slot,
                b if slot is None else b + '_s%d' % slot)
    if fam == 'market_value':
        a, b = 'mv_season_start_eur', 'mv_season_end_eur'
        return (a if slot is None else a + '_s%d' % slot,
                b if slot is None else b + '_s%d' % slot)
    # destination: the end-of-period value on the CUTOFF-SIDE season is mv_pre_transfer_eur,
    # which is dated at or before the transfer cutoff by construction. mv_season_end_eur on that
    # season resolves after the cutoff on 7.7-9.6% of rows and is therefore supporting only.
    a = 'mv_season_start_eur' if slot is None else 'mv_season_start_eur_s%d' % slot
    if slot is None or slot == 1:
        return a, 'mv_pre_transfer_eur'
    return a, 'mv_season_end_eur_s%d' % slot


# club_tier sits beside tier: both are within-competition club context for the observed season,
# one the league's level (1-8) and one the club's level inside that league (1-4). See
# feature_engineering/club_tier/CLUB_TIER_METHODOLOGY.md. It is RETROSPECTIVE -- built from a
# window centred on the season, so it describes standing rather than forecasting it.
NONMET_SINGLE = ['age', 'height', 'foot', 'minutes', 'matches', 'tier', 'club_tier']
NONMET_SLOT = ['age', 'minutes', 'matches', 'tier', 'club_tier']
STATIC = ['height', 'foot']


# The KNOWN destination environment, for destination_performance only. These are row-level, not
# per slot, and they are known at the transfer cutoff: the division and the club's competitive
# standing are fixed when the move happens, unlike the destination OUTCOME columns (minutes_d,
# matches_d, n_comps_d, tier_best_d, pos_primary_d, age_d, multi_club_season_d,
# pos_destination_season, dst_*), which stay prohibited. They are treated equivalently to the
# source-side tier and club_tier; whether they are selected is a feature-engineering decision.
# NOTE club_tier_d is RETROSPECTIVE on the destination season -- see the caveat in
# club_tier/CLUB_TIER_METHODOLOGY.md section 8 and the layer README.
DEST_KNOWN = ['tier_d', 'club_tier_d']


def candidates(fam, pos, st, depth=5):
    out = []
    if st == 'single':
        out += list(MET[pos])
        out += NONMET_SINGLE
        out += list(econ(fam))
        out += INJ
        if pos != 'GK':
            out.append('pos_primary')
        if fam == 'destination_performance':
            out += DEST_KNOWN
        return out
    out += STATIC
    if fam == 'destination_performance':
        out += DEST_KNOWN
    for k in range(1, depth + 1):
        out += ['%s_s%d' % (m, k) for m in MET[pos]]
        out += ['%s_s%d' % (c, k) for c in NONMET_SLOT]
        out += list(econ(fam, k))
        out += ['%s_s%d' % (c, k) for c in INJ]
        if pos != 'GK':
            out.append('pos_primary_s%d' % k)
        out += ['%s_s%d' % (c, k) for c in TMF]
    # mv_pre_transfer_eur is a row-level column: it appears once, not per slot
    seen, uniq = set(), []
    for c in out:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq


# ---------------------------------------------------------------- role classification
OUTCOME_D = {'minutes_d', 'matches_d', 'minutes_scope_d', 'matches_scope_d', 'n_comps_d',
             'any_in_scope_d', 'in_scope_d', 'tier_best_d', 'pos_primary_d', 'age_d', 'wy_d',
             'multi_club_season_d', 'order_time_d', '_ord_source_d', '_ord_fallback_d',
             '_ord3_d', 'in_scope_repr_d', 'in_scope_true_d', 'pos_destination_season',
             'dst_minutes', 'dst_matches'}
# tier_d and club_tier_d are NO LONGER here: they are direct raw candidate inputs for
# destination_performance (DEST_KNOWN above). club_d, comp_d, club_key_d and club_family_d stay --
# league and club IDENTITY remains reference information only.
DEST_ENV = {'season_d', 'club_d', 'club_key_d', 'club_family_d', 'club_level_d', 'comp_d',
            'fmt_d', 'season_start_d', 'season_end_d', 'win_start_d',
            'win_end_d',
            'tm_arrival_date_d', 'src_file_d', 'level_d', 'win_start_imputed_d',
            'win_start_is_imputed_d', 'comp_d_raw', 'tier_d_raw'}
SRC_ENV = {'season_s', 'club_s', 'club_key_s', 'club_family_s', 'club_level_s', 'comp_s',
           'tier_s', 'fmt_s', 'season_start_s', 'season_end_s', 'win_start_s', 'win_end_s',
           'tm_arrival_date_s', 'src_file_s', 'level_s', 'win_start_imputed_s',
           'win_start_is_imputed_s', 'minutes_s', 'matches_s', 'minutes_scope_s',
           'matches_scope_s', 'n_comps_s', 'any_in_scope_s', 'in_scope_s', 'tier_best_s',
           'pos_primary_s', 'age_s', 'wy_s', 'multi_club_season_s', 'order_time_s',
           '_ord_source_s', '_ord_fallback_s', '_ord3_s', 'in_scope_repr_s', 'in_scope_true_s',
           'comp_s_raw', 'tier_s_raw'}
LINKAGE = {'k', 'gap', 'start_gap_days', 'same_period', 'cross_calendar', 'arrival_dated',
           'rule1_ok', 'within_season_datable', 'transfer_cutoff', 'transfer_evidence',
           'ev_pair', 'ev_in', 'ev_out', 'is_return', 'same_club_family', 'internal_club_move',
           'internal_club_alias_move', 'stratum', 'u3_class', 'src_order_inferred',
           'dst_order_inferred', 'src_order_source', 'dst_order_source',
           'ord_fallback_dependent', 'ord_continuity_contradicts',
           'ord_continuity_corroborates', 'ord_unsupported_or_contradicted',
           'src_exposure_pre_cutoff', 'src_exposure_clubs_counted', 'src_exposure_ok',
           'src_season_eligible', 'in_primary_dataset', 'depth_src', 'setting', 'pos_source',
           'league_scope_corrected'}
STRUCT = {'slot', 'obs', 'rs', 'n_rows', 'depth', 'depth_name', 'depth_i', 'n_obs_seasons',
          'span_years', 'n_gap_years', 'split', 'g', 'g1', 'g2', 'g3', 'g4', 'qual_rank',
          'stratum_cls', 'slot_rs', 'cutoff_season', 'rs_s', 'obs_s',
          'version', 'n_qual_seasons', 'window_first', 'window_last', 'window_len', 'route'}
PROV = {'pid', 'wy', 'tm_id', 'obs_id', 'src_file'}
EXCL = {'weight', 'birth_country', 'inj_games_missed', 'tm_prior_paid_sale',
        'tm_identity_present', 'contract_expires', 'on_loan'}
WITHHELD = {'player_name', 'pos_career'}
SUPPORT = {'tier_best', 'n_comps', 'pos', 'comp', 'club', 'fmt', 'season_start', 'season_end',
           'birthday', 'minutes_max_spell', 'pos_from', 'pos_carry_from_season',
           'n_qual_seasons_career', 'age_resolved', 'mv_start_date', 'mv_end_date',
           'mv_anchor_date', 'mv_anchor_comp', 'mv_anchor_comp_in_scope',
           'mv_anchor_season_end', 'mv_start_eur_anchor', 'mv_anchor_eur',
           'mv_season_start_source', 'mv_pre_transfer_date', 'mv_pre_transfer_source',
           'mv_pre_transfer_lag_days', 'mv_source_season_end_eur',
           'mv_source_season_end_date', 'n_targets', 'season', 'pos_list', 'pos_dominant_share', 'pos_primary'}
STRUCTSRC = {'passport_country', 'pos_list'}

ROWS = []
SPEC = {'version': 'v3.1', 'generated': pd.Timestamp.today().strftime('%Y-%m-%d'),
        'change_v3_1': 'v3.1 registers the KNOWN destination environment, tier_d and club_tier_d, '
                       'as direct raw candidate inputs for destination_performance in both '
                       'settings, treated equivalently to the source-side tier and club_tier. '
                       'Both are fixed at the transfer cutoff. The destination OUTCOME columns '
                       '(minutes_d, matches_d, n_comps_d, tier_best_d, pos_primary_d, age_d, '
                       'multi_club_season_d, pos_destination_season, dst_*, y_*) remain '
                       'prohibited, and league and club IDENTITY (comp_d, club_d, club_key_d, '
                       'club_family_d) remains reference information only. Whether these two are '
                       'selected is a feature-engineering decision. club_tier_d carries the same '
                       'retrospective caveat as club_tier, and on the destination season it is '
                       'the more acute case -- see CLUB_TIER_METHODOLOGY.md section 8.',
        'change': 'v3 adds Club Tier (club_tier / club_tier_s1..s5 / club_tier_d): the club\'s '
                  'competitive level 1-4 within its competition-season, one per observed season '
                  'plus one destination value on transfer observations. Source: '
                  'feature_engineering/club_tier/ (CLUB_TIER_METHODOLOGY.md). It is RETROSPECTIVE '
                  '-- averaged over a window centred on the season, including the subsequent '
                  'season -- so it describes competitive standing and is not a point-in-time '
                  'forecast input without a temporal review. Missing where the resource has no '
                  'tier (never imputed).',
        'classes': {
            '1_predictive_input': 'the ONLY columns that may be a direct model input',
            '2_raw_information': 'raw information available to construct features from',
            '3_supporting': 'supporting information, provenance and structure',
            '4_target': 'prediction targets',
            '5_prohibited': 'outcome-period, withheld and excluded - never an input'},
        'cells': {}}

for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            path = os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st))
            cols = list(pd.read_parquet(path).columns)
            cand = set(candidates(fam, pos, st))
            missing = [c for c in cand if c not in cols]
            assert not missing, (fam, pos, st, 'candidates absent from the file', missing[:8])
            tgts = [c for c in cols if c.startswith('y_') and not c.startswith('avail_y_')]
            if fam in CLS:
                tgts = [c for c in cols if c == 'final_class']
            unclassified = []
            roles = {}
            for c in cols:
                m = SLOTRE.match(c)
                base = m.group(1) if m else c
                nd = base
                if c in cand:
                    roles[c] = 'predictive_input'
                # the raw FUTURE valuations the market-value target is computed from: these are
                # post-cutoff information and must never be reachable as an input.
                elif re.match(r'^mv_t[123]_eur$', c):
                    roles[c] = 'outcome_period'
                elif re.match(r'^(has_t[123]|season_end_t[123]|t[123]_comp_in_scope)$', c):
                    roles[c] = 'target_metadata'
                elif c.startswith('avail_y_'):
                    roles[c] = 'target_availability'
                elif c in tgts:
                    roles[c] = 'target'
                elif base.startswith('avail_'):
                    roles[c] = 'supporting_availability'
                elif c.startswith('ctx_'):
                    roles[c] = 'excluded'
                elif c in OUTCOME_D or base in OUTCOME_D:
                    roles[c] = 'outcome_period'
                elif c in DEST_ENV or base in DEST_ENV:
                    roles[c] = 'destination_environment'
                elif c in SRC_ENV or base in SRC_ENV:
                    roles[c] = 'source_environment'
                elif c in LINKAGE or base in LINKAGE:
                    roles[c] = 'transfer_linkage'
                elif base in EXCL:
                    roles[c] = 'excluded'
                elif base in WITHHELD:
                    roles[c] = 'withheld'
                elif base in STRUCTSRC:
                    roles[c] = 'structured_source'
                elif base in ('comp', 'club'):
                    roles[c] = 'context_reference_key'
                elif base in PROV:
                    roles[c] = 'join_provenance_only'
                elif nd in STRUCT or base.rstrip('12345') in STRUCT:
                    roles[c] = 'structural_metadata'
                elif base in SUPPORT or base in MET[pos] or base in NONMET_SINGLE \
                        or base in INJ or base in TMF or base.startswith('mv_'):
                    roles[c] = 'supporting_context'
                else:
                    roles[c] = 'UNCLASSIFIED'
                    unclassified.append(c)
            assert not unclassified, (fam, pos, st, 'UNCLASSIFIED', unclassified[:12])

            cls2 = [c for c, r in roles.items() if r in
                    ('structured_source', 'context_reference_key', 'transfer_linkage',
                     'destination_environment', 'source_environment')]
            cls3 = [c for c, r in roles.items() if r in
                    ('supporting_context', 'supporting_availability', 'structural_metadata',
                     'join_provenance_only')]
            cls4 = sorted(tgts) + sorted(c for c, r in roles.items()
                                         if r in ('target_availability', 'target_metadata'))
            cls5 = [c for c, r in roles.items() if r in
                    ('outcome_period', 'withheld', 'excluded')]
            key = '%s/%s/%s' % (fam, pos, st)
            SPEC['cells'][key] = {
                'path': 'enriched/data/%s/%s_%s.parquet' % (fam, pos, st),
                'rows': int(pd.read_parquet(path, columns=['pid']).shape[0]),
                'schema_columns': len(cols),
                'predictive_inputs': candidates(fam, pos, st),
                'predictive_inputs_by_depth': (
                    None if st == 'single'
                    else {str(dp): candidates(fam, pos, st, dp) for dp in (2, 3, 5)}),
                'raw_information': sorted(cls2),
                'supporting': sorted(cls3),
                'targets': tgts,
                'target_metadata': sorted(c for c, r in roles.items()
                                          if r in ('target_availability', 'target_metadata')),
                'prohibited': sorted(cls5)}
            for c in cols:
                ROWS.append({'objective': fam, 'position': pos, 'setting': st, 'column': c,
                             'role': roles[c],
                             'may_be_model_input': roles[c] == 'predictive_input'})

R = pd.DataFrame(ROWS)
R.to_csv(os.path.join(ROOT, 'FIELD_ROLE_REGISTRY.csv'), index=False, encoding='utf-8-sig')
json.dump(SPEC, open(os.path.join(ROOT, 'INPUT_SPECIFICATION.json'), 'w', encoding='utf-8'),
          indent=1)

print('FIELD_ROLE_REGISTRY.csv : %s rows, %d unclassified' % (format(len(R), ',d'), 0))
print('INPUT_SPECIFICATION.json: %d cells' % len(SPEC['cells']))
print()
print('%-26s %-5s %-8s %8s %10s %8s %8s %8s %8s'
      % ('objective', 'pos', 'setting', 'schema', 'CANDIDATE', 'raw', 'support', 'target',
         'prohib'))
for key, c in SPEC['cells'].items():
    fam, pos, st = key.split('/')
    print('%-26s %-5s %-8s %8d %10d %8d %8d %8d %8d'
          % (fam, pos, st, c['schema_columns'], len(c['predictive_inputs']),
             len(c['raw_information']), len(c['supporting']), len(c['targets']),
             len(c['prohibited'])))
print()
print('role totals across all 32 cells:')
for r, n in R.role.value_counts().items():
    print('   %-26s %s' % (r, format(n, ',d')))
