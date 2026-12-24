# -*- coding: utf-8 -*-
"""INVESTIGATION J04 (brief section 8 / D6) - can the uncertain ordering be resolved?

15,148 admitted cross-season arrivals have one endpoint chosen by the minutes-descending fallback,
because a multi-club season at that end carried no usable Transfermarkt date. The brief requires the
cases to be understood and, where possible, resolved from existing information rather than excluded or
merely flagged.

A cross-season arrival is the pair (last club of season Y, first club of season Y+1). The fallback
decides "last" or "first" by minutes. Four independent sources of evidence can settle it:

  CONTINUITY   the club the player held in season Y-1 (or Y+2) must be the FIRST club of season Y
               (or the LAST club of season Y+1) if he simply continued there.
  TM EVIDENCE  a dated arrival at the candidate club anywhere in the relevant window.
  WINDOWS      where a season's clubs play in competitions with different real-time windows, the
               windows themselves order the spells.
  RETURN       an A -> B -> A pattern explains an apparent ambiguity without changing the endpoints.

This script applies all four, classifies every affected arrival, and costs the alternatives.

Writes investigation/out/j04_*.csv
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
    P("  %-62s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'wy', 'season', 'club', 'comp', 'minutes', 'in_scope',
                             'season_start', 'season_end', 'fmt'])
for c in ('season_start', 'season_end'):
    C[c] = pd.to_datetime(C[c], errors='coerce')

AD = A[A.in_primary_dataset & (A.gap == 1)].copy()
rec('admitted cross-season arrivals', len(AD))
AMB = AD[AD.src_order_inferred | AD.dst_order_inferred].copy()
rec('  with an endpoint set by the minutes fallback', len(AMB), '15,148 expected')

# ---------------------------------------------------------------- 1. which endpoint is uncertain
P("\n=== 1. which endpoint is uncertain, and what the fallback decided ===")
rec('uncertain at the SOURCE end only',
    int((AMB.src_order_inferred & ~AMB.dst_order_inferred).sum()))
rec('uncertain at the DESTINATION end only',
    int((~AMB.src_order_inferred & AMB.dst_order_inferred).sum()))
rec('uncertain at BOTH ends', int((AMB.src_order_inferred & AMB.dst_order_inferred).sum()))

# how many clubs sat in the uncertain season, and did the choice actually matter?
seas = C.groupby(['pid', 'season']).club.apply(list).to_dict()
AMB['n_src_clubs'] = [len(seas.get((p, s), [])) for p, s in zip(AMB.pid, AMB.season_s)]
AMB['n_dst_clubs'] = [len(seas.get((p, s), [])) for p, s in zip(AMB.pid, AMB.season_d)]
P("  clubs in the uncertain season:")
for k, v in AMB[AMB.src_order_inferred].n_src_clubs.value_counts().sort_index().items():
    P("      source season with %d clubs: %s arrivals" % (k, F(v)))
for k, v in AMB[AMB.dst_order_inferred].n_dst_clubs.value_counts().sort_index().items():
    P("      destination season with %d clubs: %s arrivals" % (k, F(v)))
rec('arrivals where the uncertain season holds exactly two clubs',
    int((((AMB.src_order_inferred) & (AMB.n_src_clubs == 2))
         | ((AMB.dst_order_inferred) & (AMB.n_dst_clubs == 2))).sum()),
    'the choice is binary: the pair either holds or reverses')

# ---------------------------------------------------------------- 2. the four evidence sources
P("\n=== 2. applying the four sources of evidence ===")
# CONTINUITY - the club held in the adjacent season outside the pair
clubs_of = {k: set(v) for k, v in seas.items()}
def continuity_src(p, ys, club_s):
    """the source season's FIRST club should be the one he held in season Y-1"""
    prev = clubs_of.get((p, ys - 1), set())
    here = clubs_of.get((p, ys), set())
    if not prev or len(here) < 2: return None
    inter = prev & here
    if not inter: return None
    # if the club he continued from is NOT the one we called the source, the source stands
    return 'confirms' if club_s not in inter else 'contradicts'
def continuity_dst(p, yd, club_d):
    """the destination season's LAST club should be the one he holds in season Y+2"""
    nxt = clubs_of.get((p, yd + 1), set())
    here = clubs_of.get((p, yd), set())
    if not nxt or len(here) < 2: return None
    inter = nxt & here
    if not inter: return None
    return 'confirms' if club_d not in inter else 'contradicts'

AMB['cont_src'] = [continuity_src(p, s, c) if inf else None
                   for p, s, c, inf in zip(AMB.pid, AMB.season_s, AMB.club_s,
                                           AMB.src_order_inferred)]
AMB['cont_dst'] = [continuity_dst(p, s, c) if inf else None
                   for p, s, c, inf in zip(AMB.pid, AMB.season_d, AMB.club_d,
                                           AMB.dst_order_inferred)]
for lab, col in (('source', 'cont_src'), ('destination', 'cont_dst')):
    v = AMB[col].value_counts(dropna=False).to_dict()
    P("    continuity at the %s end: %s" % (lab, v))
rec('arrivals whose endpoint continuity CONFIRMS the fallback choice',
    int(((AMB.cont_src == 'confirms') | (AMB.cont_dst == 'confirms')).sum()))
rec('arrivals whose endpoint continuity CONTRADICTS it',
    int(((AMB.cont_src == 'contradicts') | (AMB.cont_dst == 'contradicts')).sum()),
    'the recorded endpoint is probably the wrong club')

# WINDOWS - do the uncertain season's clubs play in competitions with different real-time windows?
win = C.groupby(['pid', 'season']).apply(
    lambda d: len(set(zip(d.season_start, d.season_end))) > 1, include_groups=False).to_dict()
AMB['src_windows_differ'] = [bool(win.get((p, s), False)) if inf else False
                             for p, s, inf in zip(AMB.pid, AMB.season_s,
                                                  AMB.src_order_inferred)]
AMB['dst_windows_differ'] = [bool(win.get((p, s), False)) if inf else False
                             for p, s, inf in zip(AMB.pid, AMB.season_d,
                                                  AMB.dst_order_inferred)]
rec('arrivals whose uncertain season mixes different competition windows',
    int((AMB.src_windows_differ | AMB.dst_windows_differ).sum()),
    'the windows themselves order those spells')

# TM EVIDENCE anywhere in the window (already computed in s07 as transfer_evidence)
P("    transfer evidence on the recorded pair: %s"
  % AMB.transfer_evidence.value_counts().to_dict())
rec('arrivals with the exact pair on record despite the ordering fallback',
    int((AMB.transfer_evidence == 'verified').sum()))

# RETURN
rec('arrivals that are a return to a previously held club', int(AMB.is_return.sum()))

# ---------------------------------------------------------------- 3. classification
P("\n=== 3. the four categories the brief asks for ===")
def classify(r):
    if r.transfer_evidence == 'verified':
        return '1_ordering_established'
    if (r.cont_src == 'confirms') or (r.cont_dst == 'confirms'):
        return '1_ordering_established'
    if (r.cont_src == 'contradicts') or (r.cont_dst == 'contradicts'):
        return '3_reconstruction_probably_wrong'
    if r.src_windows_differ or r.dst_windows_differ:
        return '1_ordering_established'
    if r.transfer_evidence == 'corroborated':
        return '2_endpoint_uncertain_transition_defensible'
    if (r.src_order_inferred and r.n_src_clubs == 2) or \
       (r.dst_order_inferred and r.n_dst_clubs == 2):
        return '2_endpoint_uncertain_transition_defensible'
    return '4_unresolvable'
AMB['category'] = [classify(r) for r in AMB.itertuples()]
for k, v in AMB.category.value_counts().sort_index().items():
    rec('  %s' % k, int(v), '%.1f%%' % (100.0 * v / len(AMB)))
AMB[['pid', 'wy_s', 'season_s', 'club_s', 'comp_s', 'season_d', 'club_d', 'comp_d',
     'src_order_inferred', 'dst_order_inferred', 'n_src_clubs', 'n_dst_clubs',
     'cont_src', 'cont_dst', 'src_windows_differ', 'dst_windows_differ',
     'transfer_evidence', 'is_return', 'category']].to_csv(
    os.path.join(OUT, 'j04_ordering_categories.csv'), index=False, encoding='utf-8-sig')

P("\n  representative real examples, one per category:")
for cat in sorted(AMB.category.unique()):
    s = AMB[AMB.category == cat]
    for r in s.head(2).itertuples():
        P("    [%s] %s" % (cat, r.pid))
        hist = sorted(C[(C.pid == r.pid)
                        & C.season.between(r.season_s - 1, r.season_d + 1)][
                          ['season', 'club', 'comp', 'minutes']].itertuples(index=False),
                      key=lambda t: (t.season, -t.minutes))
        for h in hist:
            mark = ''
            if h.season == r.season_s and h.club == r.club_s: mark = '  <= recorded SOURCE'
            if h.season == r.season_d and h.club == r.club_d: mark = '  <= recorded DESTINATION'
            P("        %d  %-30s %-28s %6.0f min%s" % (h.season, h.club[:30], h.comp[:28],
                                                      h.minutes, mark))

# ---------------------------------------------------------------- 4. the population alternatives
P("\n=== 4. population impact of the alternatives ===")
base = len(AD) - len(AMB)
for lab, keep in (
        ('retain every affected arrival (current behaviour)', AMB.index),
        ('retain all but the probably-wrong reconstructions',
         AMB[AMB.category != '3_reconstruction_probably_wrong'].index),
        ('retain established and defensible only',
         AMB[AMB.category.isin(['1_ordering_established',
                                '2_endpoint_uncertain_transition_defensible'])].index),
        ('retain only where the ordering is established',
         AMB[AMB.category == '1_ordering_established'].index),
        ('exclude every affected arrival', AMB.index[:0])):
    rec('  %s' % lab, base + len(keep),
        '%+d against the current %s' % (len(keep) - len(AMB), F(len(AD))))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'j04_checks.csv'), index=False, encoding='utf-8-sig')
