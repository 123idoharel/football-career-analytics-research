# -*- coding: utf-8 -*-
"""INVESTIGATION 6 (brief section 5.2) - a reliable within-season population, measured.

i05 established that a shared season LABEL is not a shared season. The within-season population splits
into 6,521 arrivals whose two spells share a calendar and genuinely overlap, and 3,912 whose
competitions use different calendars and whose ordering is a label coincidence.

Two further risks have to be measured before an inclusion rule can be recommended:
  - CONTAMINATION. A Wyscout club-season row is the player's whole season at that club. If he left and
    came back inside the same season (A -> B -> A), the "source" spell contains post-transfer football.
  - DIRECTION. Without a date, nothing in the Wyscout data says which of two same-season spells came
    first. The minutes fallback is an assumption, which section 3.4 forbids.

This script measures both, then costs out four candidate rules.

Writes investigation/out/i06_*.csv
"""
import os, re, sys, json, unicodedata, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

YOUTH = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'),
                        encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'))
S = C[~C.comp.isin(YOUTH)].copy()
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
for c in ('season_start_s', 'season_end_s', 'season_start_d', 'season_end_d'):
    A[c] = pd.to_datetime(A[c], errors='coerce')
W = A[(A.gap == 0) & A.in_scope_s.astype(bool) & A.in_scope_d.astype(bool)
      & (A.minutes_d >= 900)].copy()
W['same_calendar'] = W.fmt_s == W.fmt_d
rec('within-season arrivals under examination', len(W))

# ---------------------------------------------------------------- 1. contamination: A -> B -> A
P("\n=== 1. can the source spell contain post-transfer football? ===")
# the player's clubs in the SAME season label, and whether the source club is visited more than once
# (one club-season row per club, so a within-season return to A is invisible in the row itself)
seas = S.groupby(['pid', 'season']).club.apply(list).to_dict()
W['clubs_in_season'] = [len(seas.get((p, s), [])) for p, s in zip(W.pid, W.season_d)]
rec('arrivals in a season with exactly two clubs', int((W.clubs_in_season == 2).sum()),
    '%.1f%%' % (100.0 * (W.clubs_in_season == 2).mean()))
rec('arrivals in a season with three or more clubs', int((W.clubs_in_season >= 3).sum()))
# a loan that returns inside the season is invisible: Wyscout gives ONE row per (club, season), so
# A -> B -> A collapses to two rows and the A row holds BOTH stints
rec('arrivals whose source club also appears in the NEXT season label',
    int(sum(1 for p, s, c in zip(W.pid, W.season_d, W.club_s) if c in seas.get((p, s + 1), []))),
    'a return after the season is not contamination')
# the real contamination test available to us: an explicit Transfermarkt move BACK to the source club
# dated inside the same season window
TR = pd.read_csv(os.path.join(ROOT, 'Values_Transfers_Injuries', 'transfers.csv'),
                 encoding='utf-8-sig', low_memory=False,
                 usecols=['wyscout_id', 'date', 'from_club', 'from_club_id', 'to_club',
                          'to_club_id', 'is_loan'])
TR['wy'] = TR.wyscout_id.astype('Int64').astype(str)
TR['dt'] = pd.to_datetime(TR.date, format='%d/%m/%Y', errors='coerce')
TR = TR[TR.dt.notna()].merge(C[['wy', 'pid']].drop_duplicates(), on='wy', how='inner')
PSE = {515, 123, 75, 377}
TR = TR[~TR.to_club_id.isin(PSE) & ~TR.from_club_id.isin(PSE)].copy()
def norm_lv(s):
    if s is None or (isinstance(s, float) and np.isnan(s)): return ''
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii').lower()
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'[^a-z0-9 ]', ' ', s)
    t = [x for x in s.split() if x not in {'fc', 'cf', 'sc', 'ac', 'club', 'the'}]
    return ' '.join(t) if t else re.sub(r'[^a-z0-9]', '', s)
TR['fn'] = TR.from_club.map(norm_lv); TR['tn'] = TR.to_club.map(norm_lv)
MOV = collections.defaultdict(list)
for p, f, t, d, l in zip(TR.pid, TR.fn, TR.tn, TR.dt, TR.is_loan):
    MOV[p].append((d, f, t, bool(l)))
W['src_n'] = W.club_s.map(norm_lv); W['dst_n'] = W.club_d.map(norm_lv)
def moves_in_window(p, a, b):
    return sorted([m for m in MOV.get(p, ()) if (pd.isna(a) or m[0] >= a) and (pd.isna(b) or m[0] <= b)])
back = 0; fwd = 0; nomove = 0
rows = []
W = W.reset_index(drop=True)
for r in W.itertuples():
    ms = moves_in_window(r.pid, r.season_start_d, r.season_end_d)
    to_d = [m for m in ms if m[2] == r.dst_n]
    to_s = [m for m in ms if m[2] == r.src_n]
    has_back = bool(to_d and to_s and min(m[0] for m in to_s) > min(m[0] for m in to_d))
    if has_back: back += 1
    if to_d: fwd += 1
    if not ms: nomove += 1
    rows.append({'arrival_ix': r.Index,
                 'pid': r.pid, 'season': r.season_d, 'club_s': r.club_s, 'club_d': r.club_d,
                 'comp_s': r.comp_s, 'comp_d': r.comp_d, 'same_calendar': r.same_calendar,
                 'n_moves_in_window': len(ms), 'dated_arrival_at_destination': bool(to_d),
                 'returned_to_source_after': has_back,
                 'minutes_s': r.minutes_s, 'minutes_d': r.minutes_d,
                 'is_return': r.is_return, 'src_season_eligible': r.src_season_eligible})
R = pd.DataFrame(rows)
rec('arrivals with a dated Transfermarkt arrival at the DESTINATION in the window', fwd,
    '%.1f%%' % (100.0 * fwd / len(W)))
rec('arrivals that then returned to the SOURCE club inside the same window', back,
    'the source spell would then hold post-transfer football')
rec('arrivals with no Transfermarkt move at all inside the window', nomove,
    '%.1f%% - no direct evidence of the move' % (100.0 * nomove / len(W)))
R.to_csv(os.path.join(OUT, 'i06_within_contamination.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 2. direction
P("\n=== 2. can the direction be established at all? ===")
# keyed on the ARRIVAL, not on (player, season): a player can have two arrivals in one season label,
# and joining on the pair would duplicate those rows
W = W.join(R.set_index('arrival_ix')[['dated_arrival_at_destination', 'returned_to_source_after',
                                      'n_moves_in_window']])
assert len(W) == len(R), 'the evidence join must preserve the arrival count'
W['direction_known'] = W.dated_arrival_at_destination & ~W.returned_to_source_after
rec('direction established by a dated arrival, with no return to the source',
    int(W.direction_known.sum()), '%.1f%%' % (100.0 * W.direction_known.mean()))
rec('  of which same-calendar', int((W.direction_known & W.same_calendar).sum()))
rec('  of which cross-calendar', int((W.direction_known & ~W.same_calendar).sum()))
rec('direction resting only on the minutes fallback',
    int((~W.direction_known).sum()), 'section 3.4 forbids ordering these by assumption')
rec('same competition on both sides', int((W.comp_s == W.comp_d).sum()),
    'a domestic mid-season move, the easiest to trust')

# ---------------------------------------------------------------- 3. four candidate rules
P("\n=== 3. four candidate rules, costed ===")
cands = {
 'READING_A_as_built  (Stage 1 matcher date, any calendar)':
    W.within_season_datable & W.src_season_eligible,
 'READING_B           (every within-season arrival admitted)':
    W.src_season_eligible,
 'RULE_1_direction_known (dated arrival, no return to source)':
    W.direction_known & W.src_season_eligible,
 'RULE_2_direction_known AND same calendar':
    W.direction_known & W.same_calendar & W.src_season_eligible,
}
tab = []
for k, m in cands.items():
    sub = W[m]
    rec(k, int(m.sum()), '%.1f%% of the within-season candidates' % (100.0 * m.mean()))
    tab.append({'rule': k, 'arrivals': int(m.sum()), 'players': int(sub.pid.nunique()),
                'share_of_candidates': round(float(m.mean()), 4),
                'cross_calendar': int((~sub.same_calendar).sum()),
                'returned_to_source': int(sub.returned_to_source_after.fillna(False).sum()),
                'no_tm_move_in_window': int((sub.n_moves_in_window.fillna(0) == 0).sum())})
T = pd.DataFrame(tab)
T.to_csv(os.path.join(OUT, 'i06_candidate_rules.csv'), index=False, encoding='utf-8-sig')
P("\n%s" % T.to_string(index=False))
P("\n  effect on the TOTAL destination population (cross-season is unaffected):")
base = int(A[(A.gap == 1) & A.in_scope_s.astype(bool) & A.in_scope_d.astype(bool)
             & (A.minutes_d >= 900) & A.src_season_eligible].shape[0])
rec('  eligible cross-season arrivals', base)
for r in T.itertuples():
    rec('  + %s' % r.rule.split('(')[0].strip(), base + r.arrivals)
W.to_csv(os.path.join(OUT, 'i06_within_decision_frame.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i06_checks.csv'), index=False, encoding='utf-8-sig')
