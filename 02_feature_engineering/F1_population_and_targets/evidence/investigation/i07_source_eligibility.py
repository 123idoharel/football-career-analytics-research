# -*- coding: utf-8 -*-
"""INVESTIGATION 7 (brief sections 7 and 8) - the cross-season ladder, and WHY a source season fails.

Section 8 asks for the 21,308 and 16,545 figures to be reconciled, their denominators identified, and
the single label "ineligible source season" broken into its actual causes. Section 8.2 asks for four
different playing-time quantities to be distinguished, and for a demonstration that post-transfer
minutes never help establish that the pre-transfer information is sufficient.

The eligibility test Stage 1 applies is membership of the approved shared population: (pid, season) must
be an eligible player-season, which requires >=450 minutes inside the 131 approved competitions, a
resolved position, and surviving identity adjudication. This script re-derives each of those conditions
separately for every arrival whose source season failed, so the cause is counted rather than asserted.

Writes investigation/out/i07_*.csv
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    P("  %-62s %10s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got,
                              '' if pub is None else '[published %s]' % F(pub), note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
# s01_spells IS the in-scope universe: every row is already inside the 131 approved competitions,
# tiers 1-8, seasons 2015-2025. s06_club_seasons spans every export, in scope or not.
SP = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'comp', 'club', 'minutes', 'pos_primary',
                              'pos_list'])
ALLC = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                       columns=['pid', 'season', 'club', 'minutes', 'in_scope'])
E  = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'minutes', 'pos'])
ELS = set(zip(E.pid, E.season))
DEFS = set('CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB'.split())
MIDS = set('DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3 RMF LMF AMF LAMF RAMF'.split())
FWDS = set('LW RW LWF RWF CF SS'.split())
def coarse(p):
    """the approved positional mapping from methodology section 2.5, as s02 applies it"""
    if p is None or (isinstance(p, float) and np.isnan(p)): return None
    t = str(p).split(',')[0].strip()
    if t == 'GK': return 'GK'
    if t in DEFS: return 'DEF'
    if t in MIDS: return 'MID'
    if t in FWDS: return 'FWD'
    return None

# ---------------------------------------------------------------- 1. the cross-season ladder
P("\n=== 1. the cross-season ladder (brief section 7) ===")
X = A[A.gap == 1]
rec('cross-season arrivals in the saved table', len(X))
m1 = X.minutes_d >= 900
rec('  destination spell >= 900 minutes', int(m1.sum()))
m2 = m1 & X.in_scope_s.astype(bool) & X.in_scope_d.astype(bool)
rec('  and both competitions inside the approved scope', int(m2.sum()), 110448)
m3 = m2 & X.src_season_eligible
rec('  and the SOURCE season is an eligible player-season', int(m3.sum()), 98741)
rec('  lost at the source-eligibility step', int((m2 & ~X.src_season_eligible).sum()), 11707)
P("\n  the same ladder for within-season arrivals:")
W = A[A.gap == 0]
w2 = (W.minutes_d >= 900) & W.in_scope_s.astype(bool) & W.in_scope_d.astype(bool)
rec('  within-season, destination >= 900 and both in scope', int(w2.sum()))
rec('  and the source season is eligible', int((w2 & W.src_season_eligible).sum()))
rec('  lost at the source-eligibility step', int((w2 & ~W.src_season_eligible).sum()))
rec('TOTAL lost at source eligibility, both strata',
    int((m2 & ~X.src_season_eligible).sum() + (w2 & ~W.src_season_eligible).sum()), 21308,
    'the 21,308 denominator')

# ---------------------------------------------------------------- 2. why each source season failed
P("\n=== 2. the causes, counted separately (brief section 8.1) ===")
AL = A[((A.gap == 1) & m2.reindex(A.index, fill_value=False))
       | ((A.gap == 0) & w2.reindex(A.index, fill_value=False))].copy()
BAD = AL[~AL.src_season_eligible].copy()
rec('arrivals whose source season is not an eligible player-season', len(BAD))
rec('  distinct players', BAD.pid.nunique())

# re-derive each condition from the spell layer, independently
SP['mn'] = SP.minutes.fillna(0.0)
SP['pos_coarse'] = SP.pos_primary.map(coarse).fillna(SP.pos_list.map(coarse))
min_scope = SP.groupby(['pid', 'season']).mn.sum()
min_all   = ALLC.groupby(['pid', 'season']).minutes.sum()
pos_known = SP[SP.pos_coarse.notna()].groupby(['pid', 'season']).mn.sum()
has_scope_row = set(zip(SP.pid, SP.season))
club_min = ALLC.groupby(['pid', 'season', 'club']).minutes.sum()

BAD['src_key'] = list(zip(BAD.pid, BAD.season_s))
BAD['min_in_scope']   = [min_scope.get(k, 0.0) for k in BAD.src_key]
BAD['min_all_comps']  = [min_all.get(k, 0.0) for k in BAD.src_key]
BAD['min_pos_known']  = [pos_known.get(k, 0.0) for k in BAD.src_key]
BAD['has_scope_row']  = [k in has_scope_row for k in BAD.src_key]
BAD['src_club_min']   = [club_min.get((p, s, c), 0.0)
                         for p, s, c in zip(BAD.pid, BAD.season_s, BAD.club_s)]
scope_club_min = SP.groupby(['pid', 'season', 'club']).mn.sum()
BAD['src_club_min_in_scope'] = [scope_club_min.get((p, s, c), 0.0)
                                for p, s, c in zip(BAD.pid, BAD.season_s, BAD.club_s)]

def cause(r):
    # the approved eligibility conditions, tested in the order section 2.4 states them
    if not r.has_scope_row:
        return 'A_no_in_scope_spell_in_the_source_season'
    if r.min_in_scope < 450:
        return 'B_total_in_scope_minutes_below_450'
    if r.min_pos_known <= 0:
        return 'C_no_position_derivable_from_the_season'
    return 'D_eligible_by_re_derivation_identity_or_carry'
BAD['cause'] = [cause(r) for r in BAD.itertuples()]
for k, v in BAD.cause.value_counts().sort_index().items():
    rec('  %s' % k, int(v), None, '%.1f%%' % (100.0 * v / len(BAD)))
P("\n  the source-CLUB spell, within the failing cases:")
rec('    source club spell below 450 minutes', int((BAD.src_club_min < 450).sum()),
    None, '%.1f%%' % (100.0 * (BAD.src_club_min < 450).mean()))
rec('    source club spell at or above 450 minutes', int((BAD.src_club_min >= 450).sum()),
    None, 'informative spell inside an ineligible season')
rec('      of those, with the source club in scope',
    int(((BAD.src_club_min >= 450) & BAD.in_scope_s.astype(bool)).sum()))
BAD[['pid', 'season_s', 'club_s', 'comp_s', 'minutes_s', 'src_club_min', 'min_in_scope',
     'min_all_comps', 'min_pos_known', 'has_scope_row', 'cause', 'gap', 'season_d', 'club_d',
     'comp_d', 'minutes_d']].to_csv(os.path.join(OUT, 'i07_source_failures.csv'),
                                    index=False, encoding='utf-8-sig')
P("\n  representative observations, one per cause:")
for c in sorted(BAD.cause.unique()):
    r = BAD[BAD.cause == c].iloc[0]
    P("    %s" % c)
    P("      %s season %d: %s (%s) %.0f min at the club, %.0f in scope, %.0f all competitions"
      % (r.pid, r.season_s, r.club_s, r.comp_s, r.src_club_min, r.min_in_scope, r.min_all_comps))

# ---------------------------------------------------------------- 3. the four playing-time quantities
P("\n=== 3. four different playing-time quantities (brief section 8.2) ===")
OK = AL[AL.src_season_eligible].copy()
OK['src_key'] = list(zip(OK.pid, OK.season_s))
OK['min_in_scope'] = [min_scope.get(k, 0.0) for k in OK.src_key]
OK['src_club_min'] = [club_min.get((p, s, c), 0.0)
                      for p, s, c in zip(OK.pid, OK.season_s, OK.club_s)]
OK['other_club_min'] = OK.min_in_scope - OK.src_club_min
for lab, sub in (('cross-season', OK[OK.gap == 1]), ('within-season', OK[OK.gap == 0])):
    P("\n  --- %s admitted arrivals (%s) ---" % (lab, F(len(sub))))
    rec('    source-club minutes: median', float(sub.src_club_min.median()))
    rec('    total in-scope player-season minutes: median', float(sub.min_in_scope.median()))
    rec('    minutes at OTHER clubs in the same source season: median',
        float(sub.other_club_min.median()))
    rec('    arrivals whose source CLUB spell is below 450 minutes',
        int((sub.src_club_min < 450).sum()),
        None, '%.1f%% - the season qualifies on other clubs' % (100.0
                                                                * (sub.src_club_min < 450).mean()))
    rec('      of those, source club below 270 minutes', int((sub.src_club_min < 270).sum()))
# the decisive check: for a within-season arrival, is the DESTINATION spell inside the source season's
# eligibility arithmetic?
P("\n  does post-transfer football help the source season qualify?")
WI = OK[OK.gap == 0].copy()
WI['dst_in_src_season'] = [club_min.get((p, s, c), 0.0) > 0
                           for p, s, c in zip(WI.pid, WI.season_s, WI.club_d)]
rec('    within-season arrivals whose DESTINATION club spell sits in the source season',
    int(WI.dst_in_src_season.sum()), None,
    'by construction all of them - the season label is shared')
WI['src_wo_dst'] = WI.min_in_scope - [club_min.get((p, s, c), 0.0)
                                     for p, s, c in zip(WI.pid, WI.season_s, WI.club_d)]
rec('    of those, the source season still reaches 450 WITHOUT the destination spell',
    int((WI.src_wo_dst >= 450).sum()), None,
    '%.1f%%' % (100.0 * (WI.src_wo_dst >= 450).mean()))
rec('    arrivals that qualify ONLY because the destination spell is counted',
    int((WI.src_wo_dst < 450).sum()), None,
    'post-transfer minutes are establishing pre-transfer sufficiency')
rec('      of those, the source club spell alone is below 450',
    int(((WI.src_wo_dst < 450) & (WI.src_club_min < 450)).sum()))
WI[['pid', 'season_s', 'club_s', 'comp_s', 'src_club_min', 'min_in_scope', 'src_wo_dst',
    'season_d', 'club_d', 'comp_d', 'minutes_d']].to_csv(
    os.path.join(OUT, 'i07_within_season_minute_leakage.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 4. what a relaxed rule would recover
P("\n=== 4. what an informative-source-spell rule would recover (brief section 8.3) ===")
rec('arrivals currently excluded for an ineligible source season', len(BAD))
for thr in (450, 600, 900):
    k = (BAD.src_club_min >= thr) & BAD.in_scope_s.astype(bool)
    rec('  recoverable with an in-scope source spell >= %d minutes' % thr, int(k.sum()),
        None, '%.1f%% of the excluded' % (100.0 * k.mean()))
k = (BAD.src_club_min >= 450) & BAD.in_scope_s.astype(bool) & (BAD.min_pos_known >= 450)
rec('  and with a position resolvable on the source season', int(k.sum()))
rec('  position would be UNRESOLVED for', int(((BAD.src_club_min >= 450)
                                               & BAD.in_scope_s.astype(bool)
                                               & (BAD.min_pos_known < 450)).sum()),
    None, 'these cannot be assigned to a positional dataset')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i07_checks.csv'), index=False, encoding='utf-8-sig')
