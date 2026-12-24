# -*- coding: utf-8 -*-
"""STAGE 1 / s07 - the destination-performance arrival population.

Section 3 of the approved methodology, with the six corrections the brief approves or mandates.

  D1 (MANDATORY) the positional group, metric set and target family come from information available
     BEFORE the transfer. The previous build read the position off the DESTINATION season, which is
     the outcome period. Cross-period arrivals take the source season's resolved position; same-period
     arrivals take the position resolved from PRE-CUTOFF spells only, because a consolidated
     source-season position would otherwise include the player's post-transfer activity.

  D2 chronology comes from the actual competition season windows, never from the season LABEL. A
     Finnish calendar 2024 spell followed by a Romanian 2024/25 spell carries the same label but is an
     ordinary summer move, and a date requirement must not be imposed on it. "Same period" means the
     two windows genuinely overlap in real time; only those need arrival evidence to be ordered.

  D3 source exposure for a same-period arrival counts only PRE-CUTOFF in-scope minutes. Minutes at the
     destination after the transfer, and minutes anywhere else after the cutoff, are excluded. No
     separate source-club threshold is imposed: a player may bring relevant professional information
     from more than one club before the transfer.

  D4 the >=900 destination condition is evaluated on the APPROVED COMPETITION SCOPE. s06's club-season
     grain folds a club's competitions together and keeps one representative in_scope flag, so the
     previous test summed in-scope and out-of-scope football alike. Investigation j01-j03 established
     that those folded records are genuine separate tournaments, not duplicate exports, so nothing is
     double counted - but out-of-scope minutes still must not satisfy an approved condition.

  D5 club identity is clublib's conservative key: adjudicated identifiers first, then exact normalised
     matching that PRESERVES team level. A first team, its reserve side and its youth sides stay
     distinct entities; reserve sides in approved senior leagues stay eligible. Labels that differ only
     as aliases of one club ("B 93" / "B.93", "Tochigi" / "Tochigi SC") resolve to one identity, so an
     alias pair is no longer reported as a transfer.

  D6 where a multi-club period carries no usable arrival date, the order is taken from CONTINUITY - the
     club held in the adjacent period - before the minutes fallback. The brief permits using subsequent
     observations to reconstruct the historical transfer itself; that reconstruction stays in the
     population definition and never enters the predictive representation.

Output: data/_core/s07_arrivals.parquet
READ-ONLY on every source.
"""
import os, re, sys, json, hashlib, datetime, unicodedata
import pandas as pd, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clublib

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
REF  = os.path.join(STG, 'reference')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's07_destination.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'checks': [], 'findings': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-50s %10s %s" % (n, F(g), '' if e is None else '[published %s] %+d' % (F(e), g - e)))

# ---------------------------------------------------------------- 1. the senior club history
YOUTH = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'),
                        encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'))
chk('club_seasons_all_competitions', len(C))
C = C[~C.comp.isin(YOUTH)].copy()
chk('club_seasons_senior_universe', len(C))
chk('senior_player_seasons', C.groupby(['pid', 'season']).ngroups, 758622)

# --- D4: the in-scope minutes of each club-season, at true competition grain -------------------
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'minutes', 'matches'])
SC = S1.groupby(['pid', 'season', 'club']).agg(minutes_scope=('minutes', 'sum'),
                                               matches_scope=('matches', 'sum'))
C = C.join(SC, on=['pid', 'season', 'club'])
C['minutes_scope'] = C.minutes_scope.fillna(0.0)
C['matches_scope'] = C.matches_scope.fillna(0.0)
chk('club_seasons_carrying_in_scope_minutes', int((C.minutes_scope > 0).sum()))
chk('club_seasons_whose_minutes_exceed_their_in_scope_minutes',
    int((C.minutes - C.minutes_scope > 0.5).sum()))
P("  out-of-scope minutes inside club-seasons that also hold in-scope football: %s"
  % F(int(C[(C.minutes_scope > 0)].eval('minutes - minutes_scope').clip(lower=0).sum())))

# --- D5: conservative club identity ------------------------------------------------------------
LBL = pd.DataFrame({'club': sorted(set(C.club))})
LBL['club_key'] = LBL.club.map(clublib.club_key)
LBL['club_family'] = LBL.club.map(clublib.base_name)
LBL['club_level'] = LBL.club.map(clublib.team_level)
KEY = dict(zip(LBL.club, LBL.club_key))
FAM = dict(zip(LBL.club, LBL.club_family))
LVL = dict(zip(LBL.club, LBL.club_level))
chk('distinct_club_labels', len(LBL))
chk('distinct_club_identities_after_conservative_matching', LBL.club_key.nunique())
chk('labels_resolved_onto_a_shared_identity',
    int(LBL.groupby('club_key').club.transform('size').gt(1).sum()))
C['club_key'] = C.club.map(KEY)
C['club_family'] = C.club.map(FAM)
C['club_level'] = C.club.map(LVL)
# two labels of ONE identity inside one period are one spell - fold them
before = len(C)
agg = {'minutes': 'sum', 'matches': 'sum', 'minutes_scope': 'sum', 'matches_scope': 'sum',
       'n_comps': 'sum', 'any_in_scope': 'any', 'in_scope': 'any', 'tier_best': 'min',
       'club': 'first', 'comp': 'first', 'tier': 'min', 'fmt': 'first',
       'season_start': 'min', 'season_end': 'max', 'src_file': 'first',
       'pos_primary': 'first', 'age': 'first', 'wy': 'first',
       'club_family': 'first', 'club_level': 'first'}
C = (C.sort_values(['pid', 'season', 'club_key', 'minutes'], ascending=[1, 1, 1, 0])
     .groupby(['pid', 'season', 'club_key'], as_index=False).agg(agg))
chk('club_seasons_folded_because_two_labels_name_one_club', before - len(C))

# ---------------------------------------------------------------- 2. Transfermarkt records
TR = pd.read_csv(os.path.join(ROOT, 'Values_Transfers_Injuries', 'transfers.csv'),
                 encoding='utf-8-sig', low_memory=False,
                 usecols=['wyscout_id', 'date', 'from_club', 'to_club', 'is_loan'])
chk('transfermarkt_transfer_rows', len(TR))
TR['wy'] = TR.wyscout_id.astype('Int64').astype(str)
TR['dt'] = pd.to_datetime(TR.date, format='%d/%m/%Y', errors='coerce')   # day-first, verified
chk('transfer_rows_with_an_unparsable_date', int(TR.dt.isna().sum()))
TR = TR[TR.dt.notna()].copy()
# D5: the SAME conservative key matches Transfermarkt club names, so "Porto B" no longer matches "Porto"
NM = {}
for s in pd.unique(pd.concat([TR.from_club, TR.to_club]).dropna()):
    NM[s] = clublib.club_key(s)
TR['f_n'] = TR.from_club.map(NM); TR['t_n'] = TR.to_club.map(NM)
PSEUDO = {clublib.club_key(x) for x in ['Without Club', 'Retired', 'Career break', 'Unknown',
                                        'Ban', 'Suspended', 'Pensioner']}
TRr = TR[~TR.t_n.isin(PSEUDO) & ~TR.f_n.isin(PSEUDO)].copy()
chk('transfer_rows_after_removing_status_pseudo_clubs', len(TRr))
W2P = C[['wy', 'pid']].drop_duplicates()
TRr = TRr.merge(W2P, on='wy', how='inner')
chk('transfer_rows_matched_to_a_canonical_player', len(TRr))
IN_T  = set(zip(TRr.pid, TRr.t_n))
OUT_F = set(zip(TRr.pid, TRr.f_n))
PAIR  = set(zip(TRr.pid, TRr.f_n, TRr.t_n))
DATED = TRr.groupby(['pid', 't_n']).dt.apply(list).to_dict()

# ---------------------------------------------------------------- 3. order the club history
C['win_start'] = pd.to_datetime(C.season_start, errors='coerce')
C['win_end'] = pd.to_datetime(C.season_end, errors='coerce')
# Competitions outside the approved scope carry no season window. They are never admitted as either
# endpoint, but they DO occupy a position in the player's club history, so leaving their window empty
# would push them to the end of every period and corrupt the sequence of the spells that are admitted.
# The window is imputed from the median start of the same (season, calendar format), which is what the
# format means: a European 2024 export opens in the northern summer of 2024, a calendar 2024 export in
# the early months of 2024.
chk('senior club-seasons without a competition season window', int(C.win_start.isna().sum()))
_med = (C[C.win_start.notna()].groupby(['season', 'fmt']).win_start
        .median().rename('win_start_imputed'))
C = C.join(_med, on=['season', 'fmt'])
C['win_start_is_imputed'] = C.win_start.isna() & C.win_start_imputed.notna()
C['win_start'] = C.win_start.fillna(C.win_start_imputed)
chk('  of those, imputed from the season/format median', int(C.win_start_is_imputed.sum()))
chk('  still without any window', int(C.win_start.isna().sum()))
mc = C.groupby(['pid', 'season']).club_key.transform('size')
C['multi_club_season'] = mc > 1
chk('senior_multi_club_player_seasons', C[C.multi_club_season].groupby(['pid', 'season']).ngroups)

def arrival_date(pid, cn, s0, s1):
    cand = [d for d in DATED.get((pid, cn), ())
            if (pd.isna(s0) or d >= s0 - pd.Timedelta(days=90)) and (pd.isna(s1) or d <= s1)]
    return min(cand) if cand else pd.NaT
need = C[C.multi_club_season]
ad = [arrival_date(p, c, a, b) for p, c, a, b
      in zip(need.pid, need.club_key, need.win_start, need.win_end)]
C['tm_arrival_date'] = pd.NaT
C.loc[need.index, 'tm_arrival_date'] = ad
dat = C[C.multi_club_season].groupby(['pid', 'season']).tm_arrival_date.apply(lambda s: s.notna().sum())
tot = C[C.multi_club_season].groupby(['pid', 'season']).size()
chk('multi_club_seasons_where_every_club_is_datable', int((dat == tot).sum()))
chk('multi_club_seasons_where_no_club_is_datable', int((dat == 0).sum()))
chk('multi_club_seasons_where_exactly_one_club_is_datable', int((dat == 1).sum()))
C['_key'] = list(zip(C.pid, C.season))

# --- ORDERING. Each spell is placed at the time the evidence actually puts the player there: his
# recorded arrival date at that club when Transfermarkt has one, otherwise the opening of that club's
# own competition season, which is the earliest time the record can evidence him being there. This is
# what D2 approves - "apply the actual competition season windows and transfer evidence".
#
# The previous sort instead placed every DATED spell ahead of every undated one. Investigation k04
# scored both against independent ground truth (periods where Transfermarkt records a move from one of
# the period's clubs straight to another, 7,949 of them) and the difference is not marginal:
#     dated-first (previous)   43.69% correct        order-time (this rule)   96.04% correct
# The previous rule collapses precisely where one club of a two-club period is dated and the other is
# not - 4.6% correct against 95.5% - because a recorded ARRIVAL date marks the club the player moved
# TO, so ranking it first inverts the pair. Continuity is kept, now as the tie-break for spells the
# timing evidence cannot separate, and the minutes fallback below that.
CL = C.groupby(['pid', 'season']).club_key.apply(set).to_dict()
rank = {}
multi_periods = sorted({k for k in C[C.multi_club_season]._key})
n_cont = 0
for p, y in multi_periods:
    here = list(CL.get((p, y), ()))
    if len(here) != 2: continue
    prev = CL.get((p, y - 1), set()) & set(here)
    nxt = CL.get((p, y + 1), set()) & set(here)
    first = last = None
    if len(prev) == 1:
        first = next(iter(prev)); last = [c for c in here if c != first][0]
    elif len(nxt) == 1:
        last = next(iter(nxt)); first = [c for c in here if c != last][0]
    if first is not None:
        rank[(p, y, first)] = 0; rank[(p, y, last)] = 1; n_cont += 1
chk('multi_club_periods_for_which_continuity_gives_a_verdict', n_cont)
C['_cont'] = [rank.get((p, y, k), -1) for p, y, k in zip(C.pid, C.season, C.club_key)]
C['order_time'] = C.tm_arrival_date.where(C.tm_arrival_date.notna(), C.win_start)
chk('spells_with_a_recorded_arrival_date', int(C.tm_arrival_date.notna().sum()))
chk('spells_placed_by_their_competition_season_opening',
    int(C.tm_arrival_date.isna().sum()))
# what actually decided each spell's position, for reporting and for Rule 1
_nwin = C.groupby(['pid', 'season']).order_time.transform('nunique')
C['_ord_source'] = np.where(~C.multi_club_season, 'single_club',
                    np.where(C.tm_arrival_date.notna(), 'transfermarkt_date',
                      np.where(_nwin > 1, 'season_window',
                        np.where(C._cont >= 0, 'continuity', 'minutes_fallback'))))
C['_ord_fallback'] = C._ord_source == 'minutes_fallback'
for k, v in pd.Series(C._ord_source).value_counts().items():
    chk('  ordered by %s' % k, int(v))
chk('club_seasons_sequenced_by_the_minutes_fallback', int(C._ord_fallback.sum()))
C['_ord3'] = np.where(C._cont >= 0, C._cont, 0)

# ---------------------------------------------------------------- 4. consecutive pairs = arrivals
C = C.sort_values(['pid', 'season', 'order_time', '_ord3', 'minutes', 'club_key'],
                  ascending=[True, True, True, True, False, True]).reset_index(drop=True)
C['k'] = C.groupby('pid').cumcount()
a = C; b = C.copy(); b['k'] = b.k - 1
A = a.merge(b, on=['pid', 'k'], suffixes=('_s', '_d'))
A = A[A.club_key_s != A.club_key_d].copy()
A['gap'] = A.season_d - A.season_s
chk('STARTING_POPULATION_all_distinct_club_transitions', len(A))

# --- D2: chronology from the real windows, not from the season label ---------------------------
# A move is WITHIN-SEASON only when both spells sit inside one and the same competition season in real
# time. Sharing a season LABEL is not sufficient: a Finnish calendar 2024 spell and a Romanian 2024/25
# spell carry the label 2024 but run in different windows, and the move between them is an ordinary
# move across a calendar boundary, which must not be made to satisfy a within-season date requirement.
# Nor is window overlap sufficient on its own: a European 2023/24 window and a calendar 2024 window
# overlap by six months while still describing consecutive, not concurrent, seasons.
A['start_gap_days'] = (A.win_start_d - A.win_start_s).dt.days.abs()
A['same_period'] = (A.gap == 0) & (A.start_gap_days.fillna(10 ** 6) <= 120)
A['cross_calendar'] = A.fmt_s != A.fmt_d
chk('pairs_sharing_a_season_LABEL', int((A.gap == 0).sum()))
chk('  of those, inside ONE competition season in real time', int(A.same_period.sum()))
chk('  of those, across a calendar boundary - treated as an ordinary move',
    int(((A.gap == 0) & ~A.same_period).sum()))
chk('cross-calendar pairs retained', int(A.cross_calendar.sum()))
P("  cross-calendar pairs by period: within-season=%s ordinary=%s"
  % (F(int((A.cross_calendar & A.same_period).sum())),
     F(int((A.cross_calendar & ~A.same_period).sum()))))

# Rule 1: a same-period arrival needs reliable arrival evidence and timing; a cross-period arrival
# does not, because the windows themselves establish the direction and timing
A['arrival_dated'] = A.tm_arrival_date_d.notna()
A['rule1_ok'] = (~A.same_period) | (A.arrival_dated & ~A._ord_fallback_s & ~A._ord_fallback_d)
chk('same_period_arrivals_meeting_Rule_1', int((A.same_period & A.rule1_ok).sum()))
chk('same_period_arrivals_failing_Rule_1', int((A.same_period & ~A.rule1_ok).sum()))
A['within_season_datable'] = A.rule1_ok
A['src_order_inferred'] = A._ord_fallback_s
A['dst_order_inferred'] = A._ord_fallback_d
A['src_order_source'] = A._ord_source_s
A['dst_order_source'] = A._ord_source_d
chk('arrivals_whose_sequence_used_the_minutes_fallback',
    int((A.src_order_inferred | A.dst_order_inferred).sum()))

# --- D4: the >=900 condition on the approved competition scope ---------------------------------
chk('arrivals_reaching_900_on_ALL_competitions', int((A.minutes_d >= 900).sum()))
A = A[A.minutes_scope_d >= 900].copy()
chk('after_the_900_minute_destination_condition_IN_SCOPE', len(A))
chk('players', A.pid.nunique())
# s06's in_scope flag belongs to the club-season's REPRESENTATIVE competition, an artefact of its fold.
# The true test is whether the spell holds football in an approved competition at all, which the spell
# layer answers directly. Both readings are measured, because the difference is a population change.
A['in_scope_repr_s'] = A.in_scope_s.astype(bool)
A['in_scope_repr_d'] = A.in_scope_d.astype(bool)
A['in_scope_true_s'] = A.minutes_scope_s > 0
A['in_scope_true_d'] = A.minutes_scope_d > 0
chk('both_in_scope_under_the_REPRESENTATIVE_competition_flag',
    int((A.in_scope_repr_s & A.in_scope_repr_d).sum()), 113744)
chk('both_in_scope_under_the_SPELL_LAYER_reading',
    int((A.in_scope_true_s & A.in_scope_true_d).sum()))
A = A[A.in_scope_true_s & A.in_scope_true_d].copy()
chk('both_competitions_in_the_common_scope', len(A), 113744)
chk('both_in_scope_players', A.pid.nunique(), 52793)
P("  gap distribution: %s" % A.gap.clip(upper=5).value_counts().sort_index().to_dict())
A['stratum'] = np.where(A.gap <= 1, 'primary', 'lower_evidence')

# --- D3: source exposure before the cutoff ------------------------------------------------------
# cross-period: the whole source spell precedes the destination window, so its in-scope minutes count
# same-period: only spells ordered BEFORE the destination inside that period count, and the
# destination's own minutes never do
ORD = {(p, y, k): i for p, y, k, i in zip(C.pid, C.season, C.club_key, C.k)}
SEASON_ROWS = {}
for p, y, k, m in zip(C.pid, C.season, C.club_key, C.minutes_scope):
    SEASON_ROWS.setdefault((p, y), []).append((k, m))
def pre_cutoff_exposure(pid, season_s, club_key_d, k_src, same_period):
    """in-scope minutes accumulated in the source season at or before the source spell.

    k_src is the SOURCE spell's position in the player's ordered history (A.k is the merge key, which
    the pair construction sets to the source's index; the destination sits at k_src + 1). For a
    within-season move only spells up to and including the source count, so nothing after the cutoff
    enters. The destination club is excluded by name as well, which also covers a later return to it.
    No source-club threshold is imposed: every pre-cutoff club in the season contributes.
    """
    tot = 0.0
    for k, m in SEASON_ROWS.get((pid, season_s), ()):
        if k == club_key_d: continue
        if same_period and ORD.get((pid, season_s, k), 10 ** 9) > k_src: continue
        tot += m
    return tot
A['src_exposure_pre_cutoff'] = [
    pre_cutoff_exposure(p, ys, kd, kk, sp)
    for p, ys, kd, kk, sp in zip(A.pid, A.season_s, A.club_key_d, A.k, A.same_period)]
A['src_exposure_clubs_counted'] = [
    sum(1 for k, m in SEASON_ROWS.get((p, ys), ())
        if k != kd and (not sp or ORD.get((p, ys, k), 10 ** 9) <= kk) and m > 0)
    for p, ys, kd, kk, sp in zip(A.pid, A.season_s, A.club_key_d, A.k, A.same_period)]
chk('within-season arrivals drawing exposure from more than one pre-cutoff club',
    int((A.same_period & (A.src_exposure_clubs_counted > 1)).sum()))
chk('arrivals_with_at_least_450_in_scope_minutes_before_the_cutoff',
    int((A.src_exposure_pre_cutoff >= 450).sum()))
chk('  failing that requirement', int((A.src_exposure_pre_cutoff < 450).sum()))
A['src_exposure_ok'] = A.src_exposure_pre_cutoff >= 450

EL = pd.read_parquet(os.path.join(CORE, 's02_depth.parquet'), columns=['pid', 'season'])
ELS = set(zip(EL.pid, EL.season))
A['src_season_eligible'] = [(p, s) in ELS for p, s in zip(A.pid, A.season_s)]
chk('arrivals_whose_source_season_is_not_an_eligible_player_season',
    int((~A.src_season_eligible).sum()))

# ---------------------------------------------------------------- 5. transfer evidence
A['ev_pair'] = [(p, f, t) in PAIR for p, f, t in zip(A.pid, A.club_key_s, A.club_key_d)]
A['ev_in'] = [(p, t) in IN_T for p, t in zip(A.pid, A.club_key_d)]
A['ev_out'] = [(p, f) in OUT_F for p, f in zip(A.pid, A.club_key_s)]
A['transfer_evidence'] = np.where(A.ev_pair, 'verified',
                          np.where(A.ev_in | A.ev_out, 'corroborated', 'inferred'))
for k, v in A.transfer_evidence.value_counts().items():
    chk('evidence_%s' % k, int(v))

# U3 / U7 (approved): grade every arrival whose ordering rests on the minutes fallback at one end, and
# exclude the two classes the evidence does not support. The direction of the move is fixed by the real
# season windows wherever they separate the two spells - minutes then choose only WHICH club of a
# multi-club season is the endpoint, never the direction. Continuity contradicts only where it would
# also give a verdict: if the adjacent period intersects the uncertain one in exactly one club, that
# club is where the player continued from or into, and must therefore be that period's first or last
# spell. An intersection of two or more clubs says nothing about their order.
A['ord_fallback_dependent'] = A.src_order_inferred | A.dst_order_inferred
# the direction is fixed independently of the minutes wherever the destination's competition season
# demonstrably OPENS LATER than the source's. A within-season move cannot be settled this way, because
# its two windows are one season apart by definition.
_wsep = (~A.same_period) & ((A.win_start_d - A.win_start_s).dt.days.fillna(0) > 0)
_contra, _cont_ok = [], []
for r in A[['pid', 'season_s', 'season_d', 'club_key_s', 'club_key_d',
            'src_order_inferred', 'dst_order_inferred']].itertuples():
    bad = ok = False
    if r.src_order_inferred:
        here = CL.get((r.pid, r.season_s), set())
        prev = CL.get((r.pid, r.season_s - 1), set()) & here
        if len(here) > 1 and len(prev) == 1:
            bad |= r.club_key_s in prev            # he continued FROM it, so it came first, not last
            ok |= r.club_key_s not in prev
    if r.dst_order_inferred:
        here = CL.get((r.pid, r.season_d), set())
        nxt = CL.get((r.pid, r.season_d + 1), set()) & here
        if len(here) > 1 and len(nxt) == 1:
            bad |= r.club_key_d in nxt             # he continued INTO it, so it came last, not first
            ok |= r.club_key_d not in nxt
    _contra.append(bad); _cont_ok.append(ok)
A['ord_continuity_contradicts'] = _contra
A['ord_continuity_corroborates'] = _cont_ok
A['u3_class'] = np.where(~A.ord_fallback_dependent, 'not_fallback_dependent',
                  np.where(A.ev_pair, 'A_pair_on_record',
                    np.where(A.ord_continuity_corroborates, 'B_corroborated_by_continuity',
                      np.where(A.ord_continuity_contradicts, 'D_likely_wrong',
                        np.where(_wsep, 'C_direction_certain_endpoint_inferred',
                                 'E_unsupported')))))
A['ord_unsupported_or_contradicted'] = A.u3_class.isin(['D_likely_wrong', 'E_unsupported'])
for k, v in A[A.ord_fallback_dependent].u3_class.value_counts().items():
    chk('U3_%s' % k, int(v))
chk('U7 arrivals excluded as contradicted or unsupported reconstructions',
    int(A.ord_unsupported_or_contradicted.sum()))

# ---------------------------------------------------------------- 6. depth, position, returns
D = pd.read_parquet(os.path.join(CORE, 's02_depth.parquet'))
D = D.rename(columns={'season': 'season_s'})
A = A.merge(D[[c for c in D.columns if c in ('pid', 'season_s', 'depth')]].rename(
    columns={'depth': 'depth_src'}), on=['pid', 'season_s'], how='left')
A['depth'] = A.depth_src.fillna(1).astype(int).clip(upper=5)
A['setting'] = np.where(A.depth >= 2, 'multi', 'single')

# --- D1 (MANDATORY): the positional group comes from PRE-TRANSFER information -------------------
PS = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'pos'])
POS_SEASON = dict(zip(zip(PS.pid, PS.season), PS.pos))
# the pre-cutoff position for a same-period arrival: resolved from the spells that precede the
# cutoff only, by minutes, with the approved tie-break GK > DEF > MID > FWD
COARSE = {'GK': 'GK', 'CB': 'DEF', 'LCB': 'DEF', 'RCB': 'DEF', 'LB': 'DEF', 'RB': 'DEF',
          'LWB': 'DEF', 'RWB': 'DEF', 'LB5': 'DEF', 'RB5': 'DEF',
          'DMF': 'MID', 'LDMF': 'MID', 'RDMF': 'MID', 'LCMF': 'MID', 'RCMF': 'MID',
          'LCMF3': 'MID', 'RCMF3': 'MID', 'AMF': 'MID', 'LAMF': 'MID', 'RAMF': 'MID',
          'LMF': 'MID', 'RMF': 'MID', 'LW': 'FWD', 'RW': 'FWD', 'LWF': 'FWD', 'RWF': 'FWD',
          'CF': 'FWD', 'SS': 'FWD'}
PRIO = {'GK': 0, 'DEF': 1, 'MID': 2, 'FWD': 3}
SPELL_POS = {}
for p, y, k, m, pp in zip(C.pid, C.season, C.club_key, C.minutes_scope, C.pos_primary):
    SPELL_POS.setdefault((p, y), []).append((k, m, COARSE.get(str(pp).split(',')[0].strip())))
def pre_cutoff_position(pid, season_s, club_key_d, k_d, same_period):
    acc = {}
    for k, m, pos in SPELL_POS.get((pid, season_s), ()):
        if pos is None or k == club_key_d: continue
        if same_period and ORD.get((pid, season_s, k), 10**9) > k_d: continue
        acc[pos] = acc.get(pos, 0.0) + m
    if not acc: return None
    return sorted(acc.items(), key=lambda t: (-t[1], PRIO[t[0]]))[0][0]
pos_pre = []
for r in A.itertuples():
    if r.same_period:
        pos_pre.append(pre_cutoff_position(r.pid, r.season_s, r.club_key_d, r.k, True))
    else:
        pos_pre.append(POS_SEASON.get((r.pid, r.season_s)))
A['pos'] = pos_pre
A['pos_source'] = np.where(A.same_period, 'pre_cutoff_spells', 'source_season_resolved')
chk('arrivals_with_a_pre-transfer_positional_group', int(A.pos.notna().sum()))
chk('  position unresolved from pre-transfer information', int(A.pos.isna().sum()))
# the previous build's destination-season position, retained only to report the redistribution
A = A.merge(PS.rename(columns={'season': 'season_d', 'pos': 'pos_destination_season'}),
            on=['pid', 'season_d'], how='left')
both = A[A.pos.notna() & A.pos_destination_season.notna()]
chk('arrivals_whose_pre-transfer_group_differs_from_the_destination-season_group',
    int((both.pos != both.pos_destination_season).sum()))

# --- D5: club relationships, for reporting and for the within-family question -------------------
A['same_club_family'] = A.club_family_s == A.club_family_d
A['level_s'] = A.club_level_s; A['level_d'] = A.club_level_d
chk('arrivals_between_two_sides_of_one_club_family', int(A.same_club_family.sum()))
# U1: a move between the first team and the reserve side of ONE club is an internal club movement, not
# a transfer between independent club environments, and may describe concurrent participation rather
# than a move at all. It is excluded from the destination-performance population. The reserve clubs
# themselves stay eligible: a genuine EXTERNAL transfer involving a reserve side is retained, and
# investigation k02 verifies every excluded family pair against squad concurrency and shared squad flow
# before the rule is applied.
A['internal_club_move'] = A.same_club_family & (A.club_level_s != A.club_level_d)
chk('arrivals that are an INTERNAL first-team / reserve-team movement',
    int(A.internal_club_move.sum()))
chk('  same family but the SAME declared level - not an internal promotion',
    int((A.same_club_family & (A.club_level_s == A.club_level_d)).sum()))

# U6 (approved): nine club pairs that are the SAME relationship U1 excludes but that the label-based
# family rule cannot reach, because the reserve side carries its own proper name rather than a level
# suffix. Each was verified in investigation k02 by name containment plus an explicit reserve
# designator, and each is listed here explicitly rather than inferred by a broader rule: the five
# further pairs that differ only by a legal-form token are NOT included, because that reading produces
# genuine false positives (SD Logrones and UD Logrones are different clubs) and would collapse club
# identities across the whole population. Two of the nine are an alias pair naming ONE reserve team.
U6_PAIRS = {
    ('Real Madrid Castilla', 'Real Madrid'),       ('Real Madrid C', 'Real Madrid Castilla'),
    ('Sevilla Atlético', 'Sevilla'),               ('Juventus Next Gen', 'Juventus'),
    ('Hammarby Talang', 'Hammarby'),               ('Osasuna', 'Osasuna Promesas'),
    ('Osasuna Promesas', 'Osasuna B'),             ('Osasuna B', 'Osasuna Promesas'),
    ('Barcelona B', 'Barcelona Atlètic'),
}
A['internal_club_alias_move'] = [(s, d) in U6_PAIRS for s, d in zip(A.club_s, A.club_d)]
chk('U6 arrivals between two named sides of one club, which the suffix rule cannot reach',
    int(A.internal_club_alias_move.sum()))

hist = C.groupby('pid').club_key.apply(list).to_dict()
pos_in = {}
for p, lst in hist.items():
    for i, c in enumerate(lst): pos_in.setdefault((p, c), []).append(i)
A['is_return'] = [any(i < k for i in pos_in.get((p, c), ()))
                  for p, c, k in zip(A.pid, A.club_key_d, A.k)]
chk('arrivals_that_are_a_return_to_a_previously_held_club', int(A.is_return.sum()))

# ---------------------------------------------------------------- 6b. section 10: the transfer-time
# economic information. The market value prediction objective keeps mv_end_eur untouched; this is a
# SEPARATE field with its own definition and provenance - the last Transfermarkt valuation dated at or
# before the transfer. A valuation dated after the transfer is never substituted, and where no
# pre-transfer valuation exists the information stays missing.
A['transfer_cutoff'] = A.tm_arrival_date_d.where(A.tm_arrival_date_d.notna(), A.win_start_d)
chk('arrivals_with_a_transfer_cutoff_date', int(A.transfer_cutoff.notna().sum()))
MV = pd.read_csv(os.path.join(ROOT, 'Values_Transfers_Injuries', 'market_values.csv'),
                 encoding='utf-8-sig', low_memory=False,
                 usecols=['wyscout_id', 'iso_date', 'value_eur'])
MV['wy'] = MV.wyscout_id.astype('Int64').astype(str)
MV['dt'] = pd.to_datetime(MV.iso_date, errors='coerce')
MV = MV[MV.dt.notna() & MV.value_eur.notna()]
MV = MV.merge(W2P, on='wy', how='inner')[['pid', 'dt', 'value_eur']]
chk('dated_valuations_matched_to_a_canonical_player', len(MV))
MV = MV.assign(vdt=MV.dt).sort_values('dt').reset_index(drop=True)       # globally sorted on the key
QQ = (A[['pid', 'transfer_cutoff']].reset_index().rename(columns={'index': '_ix'})
      .dropna(subset=['transfer_cutoff']).sort_values('transfer_cutoff').reset_index(drop=True))
got = pd.merge_asof(QQ, MV, left_on='transfer_cutoff', right_on='dt', by='pid',
                    direction='backward')
A['mv_pre_transfer_eur'] = np.nan
A['mv_pre_transfer_date'] = pd.NaT
A.loc[got._ix.values, 'mv_pre_transfer_eur'] = got.value_eur.values
A.loc[got._ix.values, 'mv_pre_transfer_date'] = got.vdt.values
A['mv_pre_transfer_source'] = np.where(A.mv_pre_transfer_eur.notna(),
                                       'transfermarkt_valuation_at_or_before_transfer', 'missing')
A['mv_pre_transfer_lag_days'] = (A.transfer_cutoff - A.mv_pre_transfer_date).dt.days
chk('arrivals_with_a_pre-transfer_valuation', int(A.mv_pre_transfer_eur.notna().sum()))
chk('  with none - preserved as missing', int(A.mv_pre_transfer_eur.isna().sum()))
# how many of the season valuations the previous representation would have offered refer to a LATER
# period than the transfer itself
V3 = pd.read_parquet(os.path.join(CORE, 's03_valuations.parquet'),
                     columns=['pid', 'season', 'mv_end_eur', 'mv_end_date'])
V3['mv_end_date'] = pd.to_datetime(V3.mv_end_date, errors='coerce')
A = A.merge(V3.rename(columns={'season': 'season_s', 'mv_end_eur': 'mv_source_season_end_eur',
                               'mv_end_date': 'mv_source_season_end_date'}),
            on=['pid', 'season_s'], how='left')
post = A.mv_source_season_end_date.notna() & A.transfer_cutoff.notna() & \
       (A.mv_source_season_end_date > A.transfer_cutoff)
chk('source-season valuations dated AFTER the transfer', int(post.sum()),
    )
chk('  of those, recoverable from a genuine pre-transfer valuation',
    int((post & A.mv_pre_transfer_eur.notna()).sum()))
chk('  of those, not recoverable - left missing',
    int((post & A.mv_pre_transfer_eur.isna()).sum()))

A['obs_id'] = [hashlib.sha1(('%s|%d|%s|%d|%s' % (p, ys, ks, yd, kd)).encode()).hexdigest()[:16]
               for p, ys, ks, yd, kd in zip(A.pid, A.season_s, A.club_key_s, A.season_d,
                                            A.club_key_d)]
assert A.obs_id.is_unique, 'observation ids must be unique'

# ---------------------------------------------------------------- 7. admission
_base = ((A.stratum == 'primary') & A.rule1_ok & A.src_season_eligible
         & A.src_exposure_ok & A.pos.notna())
A['in_primary_dataset'] = (_base & ~A.internal_club_move & ~A.internal_club_alias_move
                           & ~A.ord_unsupported_or_contradicted)
chk('ARRIVALS_ADMITTED_TO_THE_DATASETS', int(A.in_primary_dataset.sum()))
chk('  excluded as an internal first-team / reserve-team movement (U1)',
    int((_base & A.internal_club_move).sum()))
chk('  excluded as an internal movement between two NAMED sides of one club (U6)',
    int((_base & ~A.internal_club_move & A.internal_club_alias_move).sum()))
chk('  excluded as a contradicted or unsupported reconstruction (U7)',
    int((_base & ~A.internal_club_move & ~A.internal_club_alias_move
         & A.ord_unsupported_or_contradicted).sum()))
AD = A[A.in_primary_dataset]
chk('  distinct players', AD.pid.nunique())
chk('  same-period (within-season) observations', int(AD.same_period.sum()))
chk('  cross-period observations', int((~AD.same_period).sum()))
P("  admitted by position:       %s" % AD.pos.value_counts().to_dict())
P("  admitted by history setting: %s" % AD.setting.value_counts().to_dict())
P("  admitted by evidence:        %s" % AD.transfer_evidence.value_counts().to_dict())

A = A.drop(columns=[c for c in A.columns if c.startswith('_key') or c in ('_cont_s', '_cont_d')])
A.to_parquet(os.path.join(CORE, 's07_arrivals.parquet'), index=False)
P("\n  wrote %s rows to s07_arrivals.parquet" % F(len(A)))
os.makedirs(LOGS, exist_ok=True)
with open(os.path.join(LOGS, 's07_destination.json'), 'w', encoding='utf-8') as f:
    json.dump(LOG, f, indent=1, ensure_ascii=False)
