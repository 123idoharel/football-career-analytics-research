# -*- coding: utf-8 -*-
"""t1b - reconcile the documented Championship contribution figures (40 / 30 / 68)
with the e1 methodology: HIGH = all 375 reference high-level players, universe = O7 + lg,
no restriction to the eligible population. Mirrors e1_competition_universe.py lines
'pathway contribution among all 375'.
"""
import os, pickle, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
DATA = os.path.join(BASE, 'research', 'career_population_scope_audit', 'data')

TOP5 = frozenset({'Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1'})
NL, PT, CH = 'Eredivisie', 'Primeira Liga', 'Championship'
O7 = frozenset(TOP5 | {NL, PT})

e0 = pickle.load(open(os.path.join(DATA, 'e0_season_rows.pkl'), 'rb'))
PY = e0['PY']
REF = pickle.load(open(os.path.join(DATA, 'd2_state.pkl'), 'rb'))['REF']
HIGH = {w for w, c in REF.items() if c != 'Regular'}
print('HIGH (reference high-level, all) =', len(HIGH))

LY = collections.defaultdict(lambda: collections.defaultdict(set))
for w, yd in PY.items():
    for y, lgs in yd.items():
        for lg in lgs:
            LY[w][lg].add(y)


def useasons(w, U):
    ys = set()
    for lg in U:
        ys |= LY.get(w, {}).get(lg, set())
    return sorted(ys)


print('\n  e1 methodology: universe = O7 + lg, over all %d reference high-level players' % len(HIGH))
print('  %-16s %12s %10s %10s %10s' % ('added league', 'ever_early', 'is_RS1', 'in_RS1_3', 'early_seasons'))
for lg in (NL, PT, CH):
    U = O7 | {lg}
    ever_early = rs1 = r13 = early_seasons = 0
    for w in HIGH:
        ys = useasons(w, U)
        if not ys:
            continue
        idx = {y: i + 1 for i, y in enumerate(ys)}
        here = [y for y in ys if lg in PY[w][y]]
        if not here:
            continue
        if any(idx[y] <= 5 for y in here):
            ever_early += 1
        if idx[here[0]] == 1 and here[0] == ys[0]:
            rs1 += 1
        if any(idx[y] <= 3 for y in here):
            r13 += 1
        early_seasons += sum(1 for y in here if idx[y] <= 5)
    print('  %-16s %12d %10d %10d %10d' % (lg, ever_early, rs1, r13, early_seasons))
print('\n  documented for the Championship: 40 of 375 touched in RS1-5, RS1 for 30,'
      '\n  68 early qualifying seasons contributed')
