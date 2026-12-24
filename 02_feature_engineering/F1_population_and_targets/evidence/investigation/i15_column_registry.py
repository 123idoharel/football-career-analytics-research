# -*- coding: utf-8 -*-
"""INVESTIGATION 15 (brief section 13) - the explicit column-role registry.

The brief requires an explicit input-column SPECIFICATION rather than a prohibited-name pattern: every
column of all 32 datasets classified into one of seven roles, so that Stage 2 can read its predictive
inputs from a declared allow-list instead of excluding by name.

Roles:
  predictive_input       approved raw metric columns, and the approved raw contextual columns
  identifier             keys and labels that identify the observation
  history_structure      which seasons populate which slot, and the availability indicators
  target                 the quantity to be predicted
  target_availability    whether a target exists (leaks the target's existence)
  population_eligibility the conditions that decided admission
  validation_provenance  evidence and diagnostics kept for audit

The fields the brief names explicitly - dst_minutes, dst_matches, transfer evidence, ordering
indicators, destination spell identifiers - are necessary for population construction and validation
and are classified as such, NOT as predictive inputs.

Writes STAGE_01_COLUMN_REGISTRY.csv and investigation/out/i15_*.csv
"""
import os, re, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
DATA = os.path.join(STG, 'data')
OUT  = os.path.join(STG, 'investigation', 'out')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')

# the approved metric sets, frozen
SETS = json.load(open(os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                                   'feature_engineering', 'measurement', 'revision9',
                                   'p04_sets.json'), encoding='utf-8'))['SET']
METRICS = {k: set(v) for k, v in SETS.items() if k in ('GK', 'DEF', 'MID', 'FWD')}
ALLM = set().union(*METRICS.values())
P("approved metrics: GK %d  DEF %d  MID %d  FWD %d   distinct %d"
  % (len(METRICS['GK']), len(METRICS['DEF']), len(METRICS['MID']), len(METRICS['FWD']),
     len(ALLM)))

IDENT = {'pid', 'wy', 'tm_id', 'player_name', 'obs_id', 'depth', 'season', 'season_s', 'season_d',
         'club', 'club_s', 'club_d', 'comp', 'comp_s', 'comp_d', 'src_file'}
CONTEXT = {'age', 'height', 'weight', 'foot', 'birth_country', 'passport_country', 'tier',
           'tier_best', 'fmt', 'birthday'}
HIST = {'n_obs_seasons', 'span_years', 'n_gap_years', 'qual_rank'}
TARGETS = {'y_1', 'y_2', 'y_3', 'final_class', 'route',
           'mv_t1_eur', 'mv_t2_eur', 'mv_t3_eur'}
TAVAIL = {'has_t1', 'has_t2', 'has_t3', 'n_targets'}
ELIG = {'in_primary_dataset', 'src_season_eligible', 'stratum', 'gap', 'minutes_d', 'minutes_s',
        'in_scope', 'in_scope_s', 'in_scope_d', 'within_season_datable', 'is_return',
        'n_qual_seasons', 'window_first', 'window_last', 'window_len', 'split', 'group'}
PROV = {'transfer_evidence', 'src_order_inferred', 'dst_order_inferred', 'tm_arrival_date',
        'pos_from', 'pos_carry_from_season', 'ev_pair', 'multi_club_season', 'orderable',
        'season_start', 'season_end', 'season_start_s', 'season_end_s', 'season_start_d',
        'season_end_d', 'mv_anchor_date', 'mv_anchor_season_end', 'season_end_t1',
        'season_end_t2', 'season_end_t3', 'mv_anchor_comp', 'mv_anchor_comp_in_scope',
        't1_comp_in_scope', 't2_comp_in_scope', 't3_comp_in_scope', 'pos_career'}

SLOT = re.compile(r'^(.*)_s([1-5])$')
AVAIL = re.compile(r'^avail_(.*)$')
GAPC = re.compile(r'^g[1-4]$')
SLOTPTR = re.compile(r'^slot_s[1-5]$')

def role(col, pos, fam=''):
    base, slot = col, None
    dest = fam == 'destination_performance'
    # the destination performance target is a per-metric y_ column, one per approved metric
    if col.startswith('y_') and col[2:] in ALLM:
        return 'target', 'destination performance outcome for %s' % col[2:]
    if re.match(r'^slot_rs[1-5]$', col):
        return 'history_structure', 'which research season populates this slot'
    if col == 'pos_dominant_share':
        return 'validation_provenance', 'the share the positional tie-break rested on'
    if col in ('setting', 'version'):
        return 'identifier', 'names the dataset variant'
    if col == 'n_rows':
        return 'validation_provenance', 'record count kept for audit'
    m = SLOT.match(col)
    if m and (m.group(1) in ALLM or m.group(1) in CONTEXT or m.group(1) in
              ('minutes', 'matches', 'mv_end_eur', 'mv_start_eur')):
        base, slot = m.group(1), int(m.group(2))
    if SLOTPTR.match(col) or GAPC.match(col):
        return 'history_structure', 'which season populates the slot'
    a = AVAIL.match(base if slot else col)
    if a:
        # FREEZE CORRECTION. `avail_y_<metric>` says whether that observation's TARGET is measurable.
        # The blanket availability rule filed it under historical structure, next to the availability
        # of past inputs, where it reads as a harmless shape indicator. It is not: it is a statement
        # about the target, so it belongs to target_availability and must never be an input.
        if a.group(1).startswith('y_'):
            return 'target_availability', ('reveals whether the target %s is measurable - target-side '
                                           'information, never an input' % a.group(1))
        return 'history_structure', 'availability indicator for %s' % a.group(1)
    if col in TAVAIL:
        return 'target_availability', 'reveals whether a target exists'
    if col in TARGETS:
        return 'target', 'the quantity predicted'
    if col.startswith('dst_'):
        # FREEZE CORRECTION. `dst_order_source` is a provenance string recording HOW the destination
        # spell was sequenced ('transfermarkt_date', 'continuity', 'minutes_fallback', ...). The
        # blanket dst_ rule below labelled it a target, which would have presented Stage 2 with 44
        # destination targets instead of the 36 approved ones. Its source-side twin
        # `src_order_source` was always validation_provenance; the two now agree.
        if col in ('dst_order_inferred', 'dst_order_source'):
            return 'validation_provenance', 'how the destination spell was sequenced'
        # SECTION 7 CORRECTION. dst_minutes and dst_matches were classified as targets, which directly
        # contradicts the brief: destination minutes and matches "remain eligibility and validation
        # information, not additional prediction objectives". They decide the 900-minute condition and
        # they are the denominator the outcome is validated against. They are neither inputs nor
        # objectives.
        if col in ('dst_minutes', 'dst_matches'):
            return 'population_eligibility', ('destination exposure - decides the 900-minute '
                                              'condition and validates the outcome; never an input '
                                              'and never a prediction objective')
        # anything else on the destination side that is not a y_ target is, by definition, something
        # this classifier has not been taught. Surface it rather than let the blanket rule call it a
        # prediction objective.
        return 'UNCLASSIFIED', ('a destination-side column this classifier does not recognise; it '
                                'must be given an explicit role before the registry is trusted')
    if col in IDENT:
        return 'identifier', 'identifies the observation'
    if col in HIST:
        return 'history_structure', 'shape of the observed history'
    if col in ELIG:
        return 'population_eligibility', 'decided admission'
    if col in PROV:
        return 'validation_provenance', 'evidence kept for audit'
    if base in METRICS.get(pos, set()):
        return 'predictive_input', 'approved %s metric%s' % (
            pos, '' if slot is None else ' at history slot s%d' % slot)
    if base in ALLM:
        return 'predictive_input_OUT_OF_SET', 'approved for another position, not for %s' % pos
    if base in CONTEXT:
        return 'predictive_input', 'approved raw contextual attribute'
    if base in ('minutes', 'matches'):
        return ('population_eligibility' if slot is None else 'predictive_input',
                'exposure at the observation' if slot is None
                else 'exposure at history slot s%d' % slot)
    if base in ('mv_end_eur', 'mv_start_eur', 'mv_start_eur_anchor', 'mv_anchor_eur'):
        # SECTION 6 CORRECTION. In a DESTINATION dataset, slot s1 is the SOURCE SPELL and its
        # mv_end_eur is the valuation carried at the END of the source season. For 25,038 of the
        # candidate arrivals that date falls AFTER the transfer, so the field is not reliably
        # prediction-time information. ctx_mv_pre_transfer_eur is the approved replacement: the last
        # valuation dated at or before the transfer, with missing preserved. The field itself is kept
        # - it is an original source column and its meaning is not overwritten - but it leaves the
        # predictive allow-list for this objective. Slots s2..s5 are earlier qualifying player-seasons,
        # which close strictly before the source season, so they remain valid inputs.
        # Measured against the transfer cutoff on the admitted population: mv_end_eur at slot s1 post-
        # dates the transfer for 11,552 observations, mv_start_eur at slot s1 for 111, and mv_end_eur
        # at slot s2 for 99; slots s3-s5 are clean on this build. Rather than carve out the columns
        # that happen to be clean today - which is not a guarantee for a frozen infrastructure - the
        # rule is stated once and holds by construction: in the DESTINATION objective the only
        # approved economic input is the pre-transfer valuation, whose date is checked against the
        # cutoff when it is built. Every SEASON-anchored valuation is anchored to a season boundary,
        # not to the transfer, so none of them is in the allow-list. The columns themselves stay in
        # the datasets - an original source column is never removed and its meaning is never
        # overwritten - and the market-value objective is untouched.
        if dest:
            return 'prediction_time_unverified', ('a SEASON-anchored valuation; its date is a season '
                                                  'boundary, not the transfer, so it is outside the '
                                                  'predictive allow-list for this objective - '
                                                  'ctx_mv_pre_transfer_eur is the approved input')
        return 'predictive_input', 'raw economic observation at the cutoff'
    if base in ('pos',):
        return 'identifier', 'the positional dataset this observation belongs to'
    if base in ('on_loan', 'contract_expires'):
        return 'predictive_input', 'raw contractual attribute at the cutoff'
    if base.startswith('__') or base.startswith('_ord') or base in ('k', 'ev_in', 'ev_out',
                                                                    'ev_pair'):
        return 'validation_provenance', 'internal reconstruction helper'
    # SECTION 11 CORRECTION. The blanket suffix rule is gone. A _d suffix says WHICH SPELL a field
    # describes, not WHEN it became known, and the two are different questions. The destination club,
    # its competition and its tier are fixed by the transfer agreement and are known at the cutoff -
    # indeed the objective is to forecast performance AT a named club, so withholding them would pose
    # a different question. What must stay out is the destination's POST-ARRIVAL performance and
    # exposure. Each field below is therefore classified on its own provenance.
    # ctx_transfer_evidence grades OUR RECORDS, not the football. Admitting it as an input would let a
    # model learn from data provenance, so it is provenance, not context.
    if col == 'ctx_transfer_evidence':
        return 'validation_provenance', ('how well Transfermarkt corroborates the pair; a property of '
                                         'the evidence, never an input')
    # SECTION 7 CORRECTION. The ctx_ fields were all classified as predictive_input, which erased the
    # distinction the brief requires between APPROVED RAW PREDICTIVE INFORMATION and KNOWN DESTINATION
    # CONTEXT. They are separated here: the destination environment is context, the player's own
    # pre-transfer economic and age information is raw predictive information about the player.
    if col in ('ctx_mv_pre_transfer_eur', 'ctx_mv_pre_transfer_date',
               'ctx_mv_pre_transfer_lag_days'):
        return 'predictive_input', ('the player\'s own valuation, dated at or before the transfer '
                                    '(section 6); missing is preserved, never substituted')
    if col == 'ctx_age_at_transfer':
        return 'predictive_input', 'the player\'s age at the source spell, before the cutoff'
    if col.startswith('ctx_'):
        return 'known_destination_context', ('the destination environment and the transfer\'s own '
                                             'character, fixed by the agreement and known at the '
                                             'cutoff (section 7)')
    # the fields the approved corrections introduced, each classified on its own provenance
    CORR = {
        'mv_pre_transfer_eur': ('predictive_input',
                                'last Transfermarkt valuation dated at or before the transfer '
                                '(section 10); missing is preserved, never substituted'),
        'mv_pre_transfer_date': ('predictive_input', 'the date that valuation carries'),
        'mv_pre_transfer_lag_days': ('predictive_input',
                                     'days between that valuation and the transfer'),
        'mv_pre_transfer_source': ('predictive_input', 'provenance of the pre-transfer valuation'),
        'mv_source_season_end_eur': ('validation_provenance',
                                     'the source SEASON-END valuation, retained only to document how '
                                     'often it post-dates the transfer; NOT an input'),
        'mv_source_season_end_date': ('validation_provenance',
                                      'the date of that season-end valuation; NOT an input'),
        'pos_destination_season': ('validation_provenance',
                                   'the destination-season group the previous build routed on, kept '
                                   'only to report the D1 redistribution; NEVER an input'),
        'pos_source': ('validation_provenance', 'how the pre-transfer group was resolved'),
        'src_order_source': ('validation_provenance',
                             'how the source spell was sequenced: date, continuity or minutes'),
        'rule1_ok': ('population_eligibility', 'D2 Rule 1 - arrival evidence and timing'),
        'arrival_dated': ('population_eligibility', 'a dated arrival exists at the destination'),
        'same_period': ('known_destination_context',
                        'the move happened inside one competition season in real time'),
        'cross_calendar': ('known_destination_context',
                           'source and destination use different season formats'),
        'start_gap_days': ('known_destination_context',
                           'days between the two season windows - establishes chronology'),
        'transfer_cutoff': ('known_destination_context', 'the prediction cutoff date'),
        'same_club_family': ('known_destination_context',
                             'both sides belong to one club family (first team and reserve side)'),
        'src_exposure_pre_cutoff': ('population_eligibility',
                                    'D3 - in-scope minutes accumulated before the cutoff'),
        'src_exposure_ok': ('population_eligibility', 'D3 - the 450-minute pre-cutoff requirement'),
        'src_exposure_clubs_counted': ('validation_provenance',
                                       'how many pre-cutoff clubs the exposure drew on'),
        'internal_club_move': ('population_eligibility',
                               'U1 - a first-team / reserve-team movement inside one club family; '
                               'excluded from the destination population'),
        'internal_club_alias_move': ('population_eligibility',
                                     'U6 - the same relationship as U1 on one of nine explicitly '
                                     'listed pairs whose reserve side carries its own proper name; '
                                     'excluded from the destination population'),
        'ord_unsupported_or_contradicted': ('population_eligibility',
                                            'U7 - a reconstruction the evidence contradicts (class D) '
                                            'or does not support at all (class E); excluded'),
        'u3_class': ('validation_provenance',
                     'U3 - how well evidenced the reconstructed transition is: it grades OUR RECORDS, '
                     'not the football, so it is provenance and never an input'),
        'ord_fallback_dependent': ('validation_provenance',
                                   'whether the spell ordering rested on realised minutes at one end'),
        'ord_continuity_contradicts': ('validation_provenance',
                                       'career continuity gives a verdict and it disagrees with the '
                                       'named endpoint'),
        'ord_continuity_corroborates': ('validation_provenance',
                                        'career continuity gives a verdict and it agrees'),
    }
    if col in CORR:
        return CORR[col]
    if col.endswith('_d'):
        stem = col[:-2]
        if stem in ('minutes', 'matches', 'minutes_scope', 'matches_scope'):
            return 'population_eligibility', ('destination exposure - decides the 900-minute '
                                              'condition and validates the outcome; never an input '
                                              'and never a target')
        if stem in ('club', 'club_key', 'comp', 'season', 'club_n', 'fmt', 'club_family',
                    'club_level'):
            return 'known_destination_context', ('identifies the destination environment, fixed by '
                                                 'the transfer and known at the cutoff')
        if stem in ('tier', 'tier_best'):
            return 'known_destination_context', 'competitive tier of the destination, known at the cutoff'
        if stem in ('in_scope', 'any_in_scope', 'multi_club_season', 'orderable', 'in_scope_true',
                    'in_scope_repr'):
            return 'population_eligibility', 'decided admission on the destination side'
        if stem in ('win_start', 'win_end', 'season_start', 'season_end', 'tm_arrival_date'):
            return 'known_destination_context', 'the destination season window and arrival timing'
        if stem in ('pos_primary', 'age', 'wy', 'src_file', 'n_comps'):
            return 'destination_side_not_input', 'describes the destination spell after arrival'
        return 'destination_side_not_input', 'measured after the transfer'
    if col.endswith('_s'):
        stem = col[:-2]
        if stem in ('club', 'comp', 'season', 'club_n', 'fmt'):
            return 'identifier', 'identifies the source spell'
        if stem in ('in_scope', 'any_in_scope', 'multi_club_season', 'orderable'):
            return 'population_eligibility', 'decided admission on the source side'
        if stem in ('minutes', 'matches', 'age', 'n_comps'):
            return 'predictive_input', 'raw %s at the source spell, before the cutoff' % stem
        if stem in CONTEXT or stem in ALLM:
            return 'predictive_input', 'approved field at the source spell'
        return 'validation_provenance', 'source-side diagnostic'
    if SLOT.match(col):
        m2 = SLOT.match(col)
        st, k = m2.group(1), int(m2.group(2))
        if st in ('club', 'comp', 'fmt'):
            return 'identifier', 'identifies the spell behind history slot s%d' % k
        if st in ('n_comps', 'n_clubs', 'n_spells', 'tier', 'tier_best', 'age'):
            return 'predictive_input', 'raw %s at history slot s%d' % (st, k)
        return 'history_structure', 'structure of history slot s%d' % k
    if col in ('cutoff_season', 'depth_i', 'depth_name', 'depth_src'):
        return 'identifier', 'names the prediction cutoff this observation belongs to'
    if col in ('n_comps', 'n_clubs', 'n_spells', 'minutes_max_spell'):
        return 'predictive_input', 'raw structural attribute of the observed season'
    return 'UNCLASSIFIED', ''

rows = []
for fam in ('classification_A', 'classification_B', 'market_value', 'destination_performance'):
    for pos in ('GK', 'DEF', 'MID', 'FWD'):
        for hist in ('single', 'multi'):
            f = os.path.join(DATA, fam, '%s_%s.parquet' % (pos, hist))
            if not os.path.exists(f): continue
            cols = pd.read_parquet(f).columns if False else \
                pd.read_parquet(f, columns=None).columns
            for c in cols:
                r, why = role(c, pos, fam)
                rows.append({'family': fam, 'position': pos, 'history': hist, 'column': c,
                             'role': r, 'justification': why})
R = pd.DataFrame(rows)
# The allow-list is what section 6 asks about, so it is recorded explicitly on every row rather than
# left to be inferred from the role name. Exactly one role is admitted.
R['in_predictive_allow_list'] = R.role == 'predictive_input'
# FREEZE CLARIFICATION. `in_predictive_allow_list` flags ONE role: the approved raw professional,
# economic and demographic block. It was read as though it meant "everything feature engineering may
# use", which it never did - it left out the known destination context and the historical structure,
# both of which are known at prediction time and both of which feature engineering legitimately needs.
# Predicting how a player performs at his new club without being allowed to know which club, which
# league or which tier he joined would be absurd. So availability is now recorded as its own column.
#
# Three roles are available to feature engineering:
#   predictive_input          the approved raw metrics, economics and demographics
#   known_destination_context the transfer's known facts: destination club, league, tier, timing
#   history_structure         slot pointers, gap structure and the availability of PAST inputs
# Everything else is withheld, each for a stated reason:
#   target / target_availability   the objective, and whether the objective exists
#   prediction_time_unverified     valuations that post-date the prediction moment
#   destination_side_not_input     destination-side duplicates of source fields
#   population_eligibility         decided admission; not evidence about the player
#   validation_provenance          grades OUR RECORDS, not the football
#   identifier                     names the row
FE_AVAILABLE = {'predictive_input', 'known_destination_context', 'history_structure'}
R['available_to_feature_engineering'] = R.role.isin(FE_AVAILABLE)
# the brief's six categories, which the finer roles map onto
BRIEF = {'predictive_input': 'approved raw predictive information',
         'known_destination_context': 'known destination context',
         'history_structure': 'historical structure and availability',
         # FREEZE CORRECTION. target_availability used to sit under 'historical structure and
         # availability', where it read as a harmless shape indicator. has_t1/t2/t3, n_targets and
         # every avail_y_* are statements about the TARGET, so they belong with the targets.
         'target_availability': 'actual prediction targets',
         'identifier': 'identifiers',
         'population_eligibility': 'eligibility and validation metadata',
         'validation_provenance': 'eligibility and validation metadata',
         'destination_side_not_input': 'eligibility and validation metadata',
         'prediction_time_unverified': 'eligibility and validation metadata',
         'predictive_input_OUT_OF_SET': 'eligibility and validation metadata',
         'target': 'actual prediction targets'}
R['brief_category'] = R.role.map(BRIEF).fillna('UNMAPPED')
P("\ncolumns inspected across the 32 datasets: %s" % F(len(R)))
P("distinct column names: %s" % F(R.column.nunique()))
P("\nrole counts (column occurrences):")
for k, v in R.role.value_counts().items():
    P("  %-28s %8s" % (k, F(v)))
un = R[R.role == 'UNCLASSIFIED']
P("\nUNCLASSIFIED columns: %s" % F(un.column.nunique()))
for c in sorted(set(un.column))[:40]:
    P("    %s" % c)

# the leakage guarantee, stated as an allow-list
P("\n=== the predictive-input allow-list, per cell ===")
P("\nthe brief's six categories:")
for k, v in R.brief_category.value_counts().items():
    P("  %-44s %8s" % (k, F(v)))
spec = {}
FULL = {'_README': {
    'what_this_is': ('the per-cell input specification for the 32 frozen Stage 1 datasets. One key '
                     'per cell, named "<objective>|<position>|<setting>".'),
    'predictive_inputs': ('the approved raw professional metrics, economic information and '
                          'demographic information. This is the historical allow-list and the value '
                          'this file carried before the freeze.'),
    'known_context_inputs': ('facts about the transfer that are known at prediction time: the '
                            'destination club, its league, its tier and level, the timing and the '
                            'source-side counterparts. AVAILABLE to feature engineering. It is '
                            'classified apart from the raw metrics because it is not a measurement '
                            'of the player, not because it is withheld.'),
    'history_structure_inputs': ('slot pointers, gap structure and the availability indicators of '
                                 'PAST inputs. AVAILABLE to feature engineering.'),
    'available_to_feature_engineering': ('the union of the three blocks above - the complete set of '
                                         'columns Stage 2 may read as features.'),
    'withheld': 'every other column in the cell, grouped by the reason it is withheld.',
    'leakage_guarantee': ('no target, no target-availability indicator, no valuation that post-dates '
                          'the prediction moment and no eligibility-only column appears in '
                          'available_to_feature_engineering, in any cell. Asserted below.')}}
for (fam, pos, hist), g in R.groupby(['family', 'position', 'history']):
    key = '%s|%s|%s' % (fam, pos, hist)
    ok = sorted(g[g.in_predictive_allow_list].column)
    ctx = sorted(g[g.role == 'known_destination_context'].column)
    hst = sorted(g[g.role == 'history_structure'].column)
    av = sorted(g[g.available_to_feature_engineering].column)
    spec[key] = ok                      # the shape readers of this file already expect
    FULL[key] = {'predictive_inputs': ok,
                 'known_context_inputs': ctx,
                 'history_structure_inputs': hst,
                 'available_to_feature_engineering': av,
                 'withheld': {r: sorted(gg.column) for r, gg
                              in g[~g.available_to_feature_engineering].groupby('role')}}
    P("  %-26s %-4s %-7s  %4d predictive + %3d context + %3d structure = %4d available of %4d columns"
      % (fam, pos, hist, len(ok), len(ctx), len(hst), len(av), len(g)))
json.dump(FULL, open(os.path.join(STG, 'STAGE_01_INPUT_SPECIFICATION.json'), 'w',
                     encoding='utf-8'), indent=1, ensure_ascii=False)
R.to_csv(os.path.join(STG, 'STAGE_01_COLUMN_REGISTRY.csv'), index=False, encoding='utf-8-sig')

# verify the guarantee: no target, target-availability or classification outcome is in the allow-list
P("\n=== the guarantee ===")
# section 6: no post-transfer valuation field may be reachable through the allow-list
DST = R[R.family == 'destination_performance']
ECON = DST[DST.column.str.contains('mv_', regex=False)]
P("  destination-dataset economic columns and whether they are inputs:")
for (c, r, a) in sorted(set(zip(ECON.column, ECON.role, ECON.in_predictive_allow_list))):
    P("      %-32s %-28s input=%s" % (c, r, a))
post = ECON[ECON.in_predictive_allow_list
            & ~ECON.column.str.startswith(('ctx_mv_pre_transfer', 'mv_pre_transfer'))]
P("  post-transfer-capable valuation columns still inside the allow-list: %d  %s"
  % (len(post), sorted(set(post.column))))
# section 7: no destination exposure or post-arrival performance may be an input
dexp = DST[DST.in_predictive_allow_list
           & (DST.column.str.endswith('_d') | DST.column.str.startswith('dst_')
              | DST.column.str.startswith('y_'))]
P("  destination-side or outcome columns inside the allow-list: %d  %s"
  % (len(dexp), sorted(set(dexp.column))[:10]))
P("  dst_minutes / dst_matches role: %s"
  % sorted(set(DST[DST.column.isin(['dst_minutes', 'dst_matches'])].role)))
bad = R[(R.role == 'predictive_input') & R.column.isin(TARGETS | TAVAIL)]
P("  approved inputs that are actually a target or target-availability field: %d" % len(bad))
leak = [c for c in spec for x in spec[c] if x in TARGETS or x in TAVAIL]
P("  cells whose allow-list contains a target: %d" % len(set(leak)))
# the same guarantee, now asserted over the WHOLE feature-engineering-available set rather than the
# narrower predictive allow-list, because that wider set is what Stage 2 will actually read.
_WITHHELD_ROLES = {'target', 'target_availability', 'prediction_time_unverified',
                   'destination_side_not_input', 'population_eligibility', 'validation_provenance',
                   'identifier', 'predictive_input_OUT_OF_SET', 'UNCLASSIFIED'}
_wrong = R[R.available_to_feature_engineering & R.role.isin(_WITHHELD_ROLES)]
P("  withheld-role columns that are nevertheless marked available: %d" % len(_wrong))
# The check must be per CELL, not per column name. The same name legitimately carries different
# roles in different families: mv_end_eur is the prediction-time anchor in market_value and in both
# classification families, and a post-transfer valuation - withheld - in destination_performance.
# A name-level test conflates the two and reports a leak where none exists.
_cell = R.family + '|' + R.position + '|' + R.history + '||' + R.column
_avail_cells = set(_cell[R.available_to_feature_engineering])
for _label, _roles in [('target or target-availability', ['target', 'target_availability']),
                       ('valuations post-dating the prediction moment',
                        ['prediction_time_unverified']),
                       ('eligibility-only', ['population_eligibility', 'destination_side_not_input'])]:
    _bad = _avail_cells & set(_cell[R.role.isin(_roles)])
    P("  %s columns reachable through availability, per cell: %d  %s"
      % (_label, len(_bad), sorted(_bad)[:3]))
    assert not _bad, 'leakage: %s is available in %d cells' % (_label, len(_bad))
_availy = sorted(c for c in set(R[R.available_to_feature_engineering].column)
                 if c.startswith('avail_y_'))
P("  avail_y_* indicators reachable through availability, in any cell: %d" % len(_availy))
assert len(_wrong) == 0 and not _availy, \
    'the leakage guarantee does not hold over available_to_feature_engineering'
wrongpos = R[R.role == 'predictive_input_OUT_OF_SET']
P("  metric columns present but outside their position's approved set: %d occurrences, %d names"
  % (len(wrongpos), wrongpos.column.nunique()))
if len(wrongpos):
    P("    %s" % sorted(set(wrongpos.column))[:10])
# every approved metric must be present in its cell
P("\n  completeness of the approved sets:")
for (fam, pos, hist), g in R.groupby(['family', 'position', 'history']):
    present = set()
    for c in g.column:
        m = SLOT.match(c)
        present.add(m.group(1) if m and m.group(1) in ALLM else c)
    miss = METRICS[pos] - present
    if miss:
        P("    %-26s %-4s %-7s MISSING %d: %s" % (fam, pos, hist, len(miss),
                                                  sorted(miss)[:4]))
P("    (no output above means every approved metric is present in every cell)")
R.to_csv(os.path.join(OUT, 'i15_registry.csv'), index=False, encoding='utf-8-sig')
