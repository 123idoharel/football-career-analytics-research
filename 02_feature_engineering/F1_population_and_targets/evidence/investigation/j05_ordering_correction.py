# -*- coding: utf-8 -*-
"""INVESTIGATION J05 (brief section 8 / D6) - correcting the ordering instead of excluding.

j04 found 5,940 arrivals whose endpoint the continuity evidence contradicts. The brief permits using
subsequent observations to reconstruct and verify the historical transfer itself, so the right question
is not whether to exclude them but whether the correct endpoint can be derived.

For a multi-club season with no usable dates, continuity gives a direct answer:
  - the club the player held in the PREVIOUS season must come FIRST in this one;
  - the club he holds in the NEXT season must come LAST.
Either fact fixes the order of a two-club season completely.

This script re-derives the endpoint on that basis and reports what changes: a different source club, a
different destination club, or a pair that turns out not to be an arrival at all.

Writes investigation/out/j05_*.csv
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
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-62s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes', 'in_scope'])
SEAS = {}
for p, s, c, m in zip(C.pid, C.season, C.club, C.minutes):
    SEAS.setdefault((p, s), []).append((c, m))
CLUBS = {k: {c for c, _ in v} for k, v in SEAS.items()}

AD = A[A.in_primary_dataset & (A.gap == 1)].copy()
AMB = AD[AD.src_order_inferred | AD.dst_order_inferred].copy()
rec('affected cross-season arrivals', len(AMB))

# ---------------------------------------------------------------- re-derive the endpoint
def order_season(p, y):
    """return the clubs of (p, y) ordered first..last, using continuity where it decides, else None"""
    here = SEAS.get((p, y), [])
    if len(here) < 2: return [c for c, _ in here]
    names = [c for c, _ in here]
    prev = CLUBS.get((p, y - 1), set()) & set(names)
    nxt = CLUBS.get((p, y + 1), set()) & set(names)
    if len(names) == 2:
        a, b = names
        # the club carried in from the previous season comes first
        if len(prev) == 1:
            f = list(prev)[0]
            return [f, b if f == a else a]
        # the club carried out into the next season comes last
        if len(nxt) == 1:
            l = list(nxt)[0]
            return [b if l == a else a, l]
        return None
    # three or more: only decide when both ends are pinned and the rest is a single club
    if len(prev) == 1 and len(nxt) == 1 and len(names) == 3 and prev != nxt:
        mid = [c for c in names if c not in prev | nxt]
        if len(mid) == 1:
            return [list(prev)[0], mid[0], list(nxt)[0]]
    return None

rows = []
for r in AMB.itertuples():
    new_s, new_d = r.club_s, r.club_d
    decided_s = decided_d = False
    if r.src_order_inferred:
        o = order_season(r.pid, r.season_s)
        if o:
            new_s = o[-1]; decided_s = True          # the SOURCE is the season's LAST club
    if r.dst_order_inferred:
        o = order_season(r.pid, r.season_d)
        if o:
            new_d = o[0]; decided_d = True           # the DESTINATION is the season's FIRST club
    rows.append({'pid': r.pid, 'season_s': r.season_s, 'club_s': r.club_s,
                 'season_d': r.season_d, 'club_d': r.club_d,
                 'src_inferred': bool(r.src_order_inferred),
                 'dst_inferred': bool(r.dst_order_inferred),
                 'decided_src': decided_s, 'decided_dst': decided_d,
                 'corrected_club_s': new_s, 'corrected_club_d': new_d,
                 'source_changes': new_s != r.club_s, 'destination_changes': new_d != r.club_d,
                 'still_an_arrival': new_s != new_d,
                 'transfer_evidence': r.transfer_evidence, 'is_return': bool(r.is_return)})
R = pd.DataFrame(rows)
R.to_csv(os.path.join(OUT, 'j05_ordering_correction.csv'), index=False, encoding='utf-8-sig')

P("\n=== what continuity settles ===")
rec('arrivals whose uncertain endpoint continuity can settle',
    int((R.decided_src | R.decided_dst).sum()),
    '%.1f%%' % (100.0 * (R.decided_src | R.decided_dst).mean()))
rec('  settled and the endpoint is UNCHANGED',
    int(((R.decided_src | R.decided_dst) & ~R.source_changes & ~R.destination_changes).sum()),
    'the minutes fallback happened to be right')
rec('  settled and the SOURCE club changes', int(R.source_changes.sum()))
rec('  settled and the DESTINATION club changes', int(R.destination_changes.sum()))
rec('  settled, but the corrected pair is the SAME club on both sides',
    int(((R.decided_src | R.decided_dst) & ~R.still_an_arrival).sum()),
    'not an arrival at all - the transition is a within-season move elsewhere')
rec('arrivals continuity cannot settle', int((~R.decided_src & ~R.decided_dst).sum()),
    '%.1f%%' % (100.0 * (~R.decided_src & ~R.decided_dst).mean()))

P("\n=== the resulting disposition ===")
def disp(r):
    if not (r.decided_src or r.decided_dst):
        return 'C_unsettled_keep_as_inferred'
    if not r.still_an_arrival:
        return 'D_not_an_arrival_remove'
    if r.source_changes or r.destination_changes:
        return 'B_corrected_to_a_different_club'
    return 'A_confirmed_unchanged'
R['disposition'] = [disp(r) for r in R.itertuples()]
for k, v in R.disposition.value_counts().sort_index().items():
    rec('  %s' % k, int(v), '%.1f%%' % (100.0 * v / len(R)))

P("\n  representative real examples:")
for d in sorted(R.disposition.unique()):
    for r in R[R.disposition == d].head(1).itertuples():
        P("    [%s] %s" % (d, r.pid))
        for y in range(r.season_s - 1, r.season_d + 2):
            for c, m in sorted(SEAS.get((r.pid, y), []), key=lambda t: -t[1]):
                tag = ''
                if y == r.season_s and c == r.club_s: tag += '  recorded SOURCE'
                if y == r.season_d and c == r.club_d: tag += '  recorded DESTINATION'
                if y == r.season_s and c == r.corrected_club_s and r.source_changes:
                    tag += '  <= CORRECTED SOURCE'
                if y == r.season_d and c == r.corrected_club_d and r.destination_changes:
                    tag += '  <= CORRECTED DESTINATION'
                P("        %d  %-32s %7.0f min%s" % (y, c[:32], m, tag))

P("\n=== population impact ===")
base = len(AD) - len(AMB)
rec('cross-season arrivals with no ordering problem', base)
rec('plus affected arrivals retained after correction',
    int((R.disposition != 'D_not_an_arrival_remove').sum()))
rec('  total corrected cross-season population',
    base + int((R.disposition != 'D_not_an_arrival_remove').sum()),
    'against the current %s' % F(len(AD)))
rec('arrivals removed because the corrected pair is not an arrival',
    int((R.disposition == 'D_not_an_arrival_remove').sum()))
rec('arrivals whose source or destination club is corrected',
    int((R.disposition == 'B_corrected_to_a_different_club').sum()),
    'retained, but pointing at the right club')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'j05_checks.csv'), index=False, encoding='utf-8-sig')
