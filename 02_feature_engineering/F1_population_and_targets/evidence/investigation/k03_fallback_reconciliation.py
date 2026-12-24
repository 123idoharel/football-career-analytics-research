# -*- coding: utf-8 -*-
"""INVESTIGATION K03 (brief section 3 / U3) - 3,772 against 10,264.

Two figures were reported and they do not describe the same thing.

  3,772   j05, category C. Measured on the PRE-CORRECTION admitted population (98,742 cross-season
          arrivals), of which 15,148 had an endpoint chosen by the minutes fallback. Continuity could
          settle 11,376 of those; 3,772 it could not. That was a SIMULATION - continuity ordering was
          not yet in the build when the figure was produced.
  10,264  the REBUILT population. Continuity ordering is now applied inside s07, so a different, newly
          measured set of admitted arrivals still depends on the minutes fallback at one end.

The two populations are not nested and the two measurements are not of the same quantity. This script
establishes the relationship by matching the pre-correction cases into the rebuilt population
observation by observation, then answers the six questions the brief asks in order, and ends with a
recommendation costed in observations and players.

Writes investigation/out/k03_*.csv
READ-ONLY on every source.
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
sys.path.insert(0, os.path.join(STG, 'scripts'))
import clublib
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
AD = A[A.in_primary_dataset].copy()
AD['fallback'] = AD.src_order_inferred | AD.dst_order_inferred
rec('admitted destination-performance observations', len(AD))
rec('  depending on the minutes fallback at one end', int(AD.fallback.sum()))
rec('    at the SOURCE end only', int((AD.src_order_inferred & ~AD.dst_order_inferred).sum()))
rec('    at the DESTINATION end only', int((~AD.src_order_inferred & AD.dst_order_inferred).sum()))
rec('    at BOTH ends', int((AD.src_order_inferred & AD.dst_order_inferred).sum()))
FB = AD[AD.fallback].copy()

# ---------------------------------------------------------------- Q1/Q2. are the 3,772 still here?
P("\n=== Q1/Q2. the pre-correction cases, matched into the rebuilt population ===")
J = pd.read_csv(os.path.join(OUT, 'j04_ordering_categories.csv'), encoding='utf-8-sig')
rec('pre-correction fallback-affected arrivals (j04)', len(J))
for k, v in J.category.value_counts().sort_index().items():
    rec('  %s' % k, int(v))
JC = J[J.category == '2_endpoint_uncertain_transition_defensible']
# j05's categories are the ones the brief quotes; rebuild category C exactly as j05 defined it
JJ = pd.read_csv(os.path.join(OUT, 'j05_ordering_correction.csv'), encoding='utf-8-sig')
rec('j05 rows', len(JJ))
# j05's disposition, rebuilt from its own saved columns exactly as j05 defined it (j05 line 106-117)
JJ['disposition'] = np.where(~JJ.decided_src & ~JJ.decided_dst, 'C_unsettled_keep_as_inferred',
                      np.where(~JJ.still_an_arrival, 'D_not_an_arrival_remove',
                        np.where(JJ.source_changes | JJ.destination_changes,
                                 'B_corrected_to_a_different_club', 'A_confirmed_unchanged')))
for k, v in JJ.disposition.value_counts().sort_index().items():
    rec('  j05 %s' % k, int(v))
CAT_C = JJ[JJ.disposition == 'C_unsettled_keep_as_inferred']
rec('the 3,772 of the brief - j05 category C', len(CAT_C))

# the rebuilt population is keyed on the conservative club identity, so the pre-correction LABELS are
# mapped through the same key before matching
def key_of(df, cs, cd):
    return list(zip(df.pid, df.season_s.astype(int), df[cs].map(clublib.club_key),
                    df.season_d.astype(int), df[cd].map(clublib.club_key)))
AD_keys = set(key_of(AD, 'club_s', 'club_d'))
ALL_keys = set(key_of(A, 'club_s', 'club_d'))
FB_keys = set(key_of(FB, 'club_s', 'club_d'))
CAT_C = CAT_C.copy()
CAT_C['key'] = key_of(CAT_C, 'club_s', 'club_d')
CAT_C['in_rebuilt_candidates'] = [k in ALL_keys for k in CAT_C.key]
CAT_C['in_rebuilt_admitted'] = [k in AD_keys for k in CAT_C.key]
CAT_C['still_fallback'] = [k in FB_keys for k in CAT_C.key]
rec('  of the 3,772, present as a candidate pair in the rebuilt population',
    int(CAT_C.in_rebuilt_candidates.sum()))
rec('  of the 3,772, ADMITTED in the rebuilt population',
    int(CAT_C.in_rebuilt_admitted.sum()),
    '%.1f%%' % (100.0 * CAT_C.in_rebuilt_admitted.mean()))
rec('  of the 3,772, admitted AND still fallback-dependent', int(CAT_C.still_fallback.sum()))
rec('  of the 3,772, no longer an arrival at all after the corrections',
    int((~CAT_C.in_rebuilt_candidates).sum()),
    'the pair does not exist once continuity ordering and the club key are applied')
J['key'] = key_of(J, 'club_s', 'club_d')
J['in_rebuilt_admitted'] = [k in AD_keys for k in J.key]
J['still_fallback'] = [k in FB_keys for k in J.key]
rec('of all 15,148 pre-correction affected arrivals, admitted in the rebuilt population',
    int(J.in_rebuilt_admitted.sum()))
rec('  and still fallback-dependent', int(J.still_fallback.sum()))
JKEY = set(J.key)
FB['was_in_the_pre_correction_affected_set'] = [k in JKEY for k in key_of(FB, 'club_s', 'club_d')]
rec('of the fallback-dependent set, how many were in the pre-correction set of 15,148',
    int(FB.was_in_the_pre_correction_affected_set.sum()),
    '%.1f%%' % (100.0 * FB.was_in_the_pre_correction_affected_set.mean()))
CCKEY = set(CAT_C.key)
FB['was_category_C'] = [k in CCKEY for k in key_of(FB, 'club_s', 'club_d')]
rec('  of which, category C (the 3,772)', int(FB.was_category_C.sum()))
rec('of the fallback-dependent set, NEW - not in the pre-correction set',
    int((~FB.was_in_the_pre_correction_affected_set).sum()))

# ---------------------------------------------------------------- Q3. how did the new ones arrive?
P("\n=== Q3. where the newly fallback-dependent arrivals came from ===")
NEW = FB[~FB.was_in_the_pre_correction_affected_set]
rec('newly fallback-dependent admitted arrivals', len(NEW))
P("  j04 measured only gap == 1 pairs; the rebuilt population also admits gap == 0 pairs that are")
P("  cross-calendar rather than within-season, which j04 never looked at:")
rec('  of the new ones, gap == 0 (same season label, different real window)',
    int((NEW.gap == 0).sum()))
rec('  of the new ones, gap == 1', int((NEW.gap == 1).sum()))
P("  the corrections that move an arrival INTO the admitted population:")
rec('  new ones whose positional group now resolves from pre-transfer information',
    int(NEW.pos.notna().sum()), 'D1 - the previous build used the destination season')
rec('  new ones admitted by the in-scope 900-minute test', int((NEW.minutes_d >= 900).sum()),
    'D4 - and %s of them do NOT reach 900 on all competitions'
    % F(int((NEW.minutes_d < 900).sum())))
P("  ordering-source pairs among the new ones:")
for (a, b), n in NEW.groupby(['src_order_source', 'dst_order_source']).size() \
        .sort_values(ascending=False).head(8).items():
    P("      %-20s %-20s %6s" % (a, b, F(n)))

# ---------------------------------------------------------------- Q4. endpoints or intermediates?
P("\n=== Q4. does the fallback set the ENDPOINTS or only the order of intermediate spells? ===")
# A cross-period pair is directed by the calendar: the destination window opens after the source
# window. The fallback then chooses only WHICH club of a multi-club season is the endpoint. Where the
# two windows are indistinguishable the fallback does decide the direction, and that is a different,
# weaker claim.
FB['dir_from_window'] = (FB.win_start_d - FB.win_start_s).dt.days
FB['direction_fixed_by_calendar'] = (~FB.same_period) & (FB.dir_from_window > 0)
rec('fallback-dependent arrivals whose DIRECTION is fixed by the real season windows',
    int(FB.direction_fixed_by_calendar.sum()),
    '%.1f%% - minutes choose the endpoint club, not the direction'
    % (100.0 * FB.direction_fixed_by_calendar.mean()))
rec('  of those, the destination window opens a full season later (gap == 1)',
    int((FB.direction_fixed_by_calendar & (FB.gap == 1)).sum()))
rec('  of those, the same season LABEL across a calendar boundary (gap == 0)',
    int((FB.direction_fixed_by_calendar & (FB.gap == 0)).sum()))
rec('fallback-dependent arrivals where the windows do NOT separate the two spells',
    int((~FB.direction_fixed_by_calendar).sum()),
    'here the fallback would decide the direction itself')
amb = FB[~FB.direction_fixed_by_calendar]
if len(amb):
    P("    their window gap in days: %s" % amb.dir_from_window.describe()[['min', '50%', 'max']]
      .round(1).to_dict())
    P("    their season gap: %s" % amb.gap.value_counts().sort_index().to_dict())

# ---------------------------------------------------------------- Q5. independent corroboration
P("\n=== Q5. independent evidence for the reconstructed transition ===")
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'minutes'])
C['club_key'] = C.club.map(clublib.club_key)
HELD = C.groupby(['pid', 'season']).club_key.apply(set).to_dict()
def continuity_support(r):
    """the club NOT chosen as the endpoint should be the one the player continued from, or to."""
    out = []
    if r.src_order_inferred:
        here = HELD.get((r.pid, r.season_s), set())
        prev = HELD.get((r.pid, r.season_s - 1), set()) & here
        other = here - {r.club_key_s}
        if prev and other and prev <= other:
            out.append('src_other_club_continues_from_previous_season')
    if r.dst_order_inferred:
        here = HELD.get((r.pid, r.season_d), set())
        nxt = HELD.get((r.pid, r.season_d + 1), set()) & here
        other = here - {r.club_key_d}
        if nxt and other and nxt <= other:
            out.append('dst_other_club_continues_into_next_season')
    return '|'.join(out)
FB['continuity_support'] = [continuity_support(r) for r in FB.itertuples()]
rec('fallback-dependent arrivals with TRANSFERMARKT evidence for the exact pair',
    int((FB.transfer_evidence == 'verified').sum()),
    '%.1f%%' % (100.0 * (FB.transfer_evidence == 'verified').mean()))
rec('  with evidence for one side only (corroborated)',
    int((FB.transfer_evidence == 'corroborated').sum()))
rec('  with no Transfermarkt record on either side (inferred)',
    int((FB.transfer_evidence == 'inferred').sum()))
rec('fallback-dependent arrivals corroborated by career continuity at the other club',
    int((FB.continuity_support != '').sum()))
FB['supported'] = ((FB.transfer_evidence == 'verified') | (FB.continuity_support != '')
                   | FB.direction_fixed_by_calendar)
rec('fallback-dependent arrivals with at least one independent support', int(FB.supported.sum()),
    '%.1f%%' % (100.0 * FB.supported.mean()))

# ---------------------------------------------------------------- Q6. genuinely unsupported
P("\n=== Q6. what remains genuinely unsupported ===")
FB['unsupported'] = ~FB.supported
rec('fallback-dependent arrivals with NO independent support', int(FB.unsupported.sum()))
# and the stronger test the brief cares about: is the reconstruction probably WRONG, not merely
# unproven? Continuity CONTRADICTS the choice when the club we named as the endpoint is itself the
# one the player continued from or into.
def contradicted(r):
    """Continuity contradicts only where it would also give a VERDICT.

    If the adjacent period intersects the uncertain one in exactly one club, that club is where the
    player continued from (or into) and must therefore be the FIRST (or LAST) spell of the period. If
    the intersection holds two or more clubs the player held both sides in the adjacent period too,
    which says nothing about their order - an earlier version of this test counted those as
    contradictions and overstated the residual.
    """
    if r.src_order_inferred:
        here = HELD.get((r.pid, r.season_s), set())
        prev = HELD.get((r.pid, r.season_s - 1), set()) & here
        if len(here) > 1 and len(prev) == 1 and r.club_key_s in prev:
            return True            # the source is the club he continued FROM, so it came first
    if r.dst_order_inferred:
        here = HELD.get((r.pid, r.season_d), set())
        nxt = HELD.get((r.pid, r.season_d + 1), set()) & here
        if len(here) > 1 and len(nxt) == 1 and r.club_key_d in nxt:
            return True            # the destination is the club he continued INTO, so it came last
    return False
FB['continuity_contradicts'] = [contradicted(r) for r in FB.itertuples()]
rec('fallback-dependent arrivals whose endpoint continuity CONTRADICTS',
    int(FB.continuity_contradicts.sum()),
    'the named endpoint is the club the player continued from or into')
rec('  of those, also carrying Transfermarkt evidence for the exact pair',
    int((FB.continuity_contradicts & (FB.transfer_evidence == 'verified')).sum()),
    'a return or a loan explains these - the pair is on record')
FB['likely_wrong'] = FB.continuity_contradicts & (FB.transfer_evidence != 'verified')
rec('fallback-dependent arrivals that are LIKELY WRONG', int(FB.likely_wrong.sum()))

def cls(r):
    if r.transfer_evidence == 'verified': return 'A_pair_on_record'
    if r.likely_wrong: return 'D_likely_wrong'
    if r.continuity_support: return 'B_corroborated_by_continuity'
    if r.direction_fixed_by_calendar: return 'C_direction_certain_endpoint_inferred'
    return 'E_unsupported'
FB['u3_class'] = [cls(r) for r in FB.itertuples()]
P("\n  the final breakdown of the fallback-dependent arrivals:")
for k, v in FB.u3_class.value_counts().sort_index().items():
    rec('  %s' % k, int(v), '%.1f%%' % (100.0 * v / len(FB)))

# ---------------------------------------------------------------- representative real observations
P("\n=== representative real observations ===")
for cat in sorted(FB.u3_class.unique()):
    r = FB[FB.u3_class == cat].iloc[0]
    P("\n  [%s]  %s" % (cat, r.pid))
    P("      recorded transition: %s %s (%s)  ->  %s %s (%s)"
      % (r.season_s, r.club_s, r.comp_s, r.season_d, r.club_d, r.comp_d))
    P("      ordering: source=%s destination=%s | evidence=%s | windows %s -> %s"
      % (r.src_order_source, r.dst_order_source, r.transfer_evidence,
         str(r.win_start_s)[:10], str(r.win_start_d)[:10]))
    h = C[(C.pid == r.pid) & C.season.between(r.season_s - 1, r.season_d + 1)]
    for q in h.sort_values(['season', 'minutes'], ascending=[True, False]).itertuples():
        mark = ''
        if q.season == r.season_s and q.club_key == r.club_key_s: mark = '   <= SOURCE'
        if q.season == r.season_d and q.club_key == r.club_key_d: mark = '   <= DESTINATION'
        P("        %d  %-32s %7.0f min%s" % (q.season, str(q.club)[:32], q.minutes, mark))

# ---------------------------------------------------------------- the population implications
P("\n=== population implications of each option ===")
base = len(AD) - len(FB)
for lab, sel in (
        ('retain every fallback-dependent arrival (current)', FB.index),
        ('exclude only the likely-wrong reconstructions', FB[~FB.likely_wrong].index),
        ('exclude likely-wrong and wholly unsupported',
         FB[~FB.likely_wrong & (FB.u3_class != 'E_unsupported')].index),
        ('retain only where the pair is on record or continuity agrees',
         FB[FB.u3_class.isin(['A_pair_on_record', 'B_corroborated_by_continuity'])].index),
        ('exclude every fallback-dependent arrival', FB.index[:0])):
    keep = AD.loc[sorted(set(AD.index) - set(FB.index)) + sorted(sel)]
    rec('  %s' % lab, len(keep),
        '%+d obs, %s players' % (len(keep) - len(AD), F(keep.pid.nunique())))

FB[['obs_id', 'pid', 'season_s', 'club_s', 'comp_s', 'season_d', 'club_d', 'comp_d', 'gap',
    'src_order_source', 'dst_order_source', 'src_order_inferred', 'dst_order_inferred',
    'direction_fixed_by_calendar', 'transfer_evidence', 'continuity_support',
    'continuity_contradicts', 'likely_wrong', 'u3_class', 'pos', 'setting',
    'was_in_the_pre_correction_affected_set', 'was_category_C']].to_csv(
    os.path.join(OUT, 'k03_fallback_classification.csv'), index=False, encoding='utf-8-sig')
CAT_C[['pid', 'season_s', 'club_s', 'season_d', 'club_d', 'in_rebuilt_candidates',
       'in_rebuilt_admitted', 'still_fallback']].to_csv(
    os.path.join(OUT, 'k03_category_C_tracking.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'k03_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote k03_checks.csv, k03_fallback_classification.csv, k03_category_C_tracking.csv")
