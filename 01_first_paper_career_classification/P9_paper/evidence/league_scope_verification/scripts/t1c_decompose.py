# -*- coding: utf-8 -*-
"""t1c - decompose the input-coverage gain: who is new, and who merely starts earlier."""
import os, pickle, collections, csv, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
DATA = os.path.join(BASE, 'research', 'career_population_scope_audit', 'data')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

TOP5 = frozenset({'Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1'})
NL, PT, CH = 'Eredivisie', 'Primeira Liga', 'Championship'
U8 = frozenset(TOP5 | {NL, PT, CH})

e0 = pickle.load(open(os.path.join(DATA, 'e0_season_rows.pkl'), 'rb'))
PY, NAME = e0['PY'], e0['NAME']
REF = pickle.load(open(os.path.join(DATA, 'd2_state.pkl'), 'rb'))['REF']
Q1 = {x['wyscout_id']: x['final_class'] for x in csv.DictReader(
    open(os.path.join(DATA, 'verify_q1_player_level.csv'), encoding='utf-8-sig'))}
REF_S = {w for w, c in REF.items() if c == 'Superstar'}
REF_E = {w for w, c in REF.items() if c == 'Elite'}

LY = collections.defaultdict(lambda: collections.defaultdict(set))
for w, yd in PY.items():
    for y, lgs in yd.items():
        for lg in lgs:
            LY[w][lg].add(y)
us = lambda w, U: sorted(set().union(*[LY[w].get(lg, set()) for lg in U]) if LY.get(w) else [])

pop8 = {w for w in LY if len(us(w, U8)) >= 6}
pop5 = {w for w in LY if len(us(w, TOP5)) >= 6}
print('U8 population %d   O5 population %d' % (len(pop8), len(pop5)))
print('O5 population is a subset of the U8 population: %s' % (pop5 <= pop8))
only8 = pop8 - pop5
print('\n  (a) eligible ONLY with eight leagues            %5d  (%.1f%% of 2,101)'
      % (len(only8), 100.0 * len(only8) / len(pop8)))
print('  (b) eligible under either configuration         %5d' % len(pop5))

earlier_in5 = []
for w in pop5:
    y8, y5 = us(w, U8), us(w, TOP5)
    if y8[0] < y5[0]:
        earlier_in5.append((w, y5[0] - y8[0]))
print('      of (b), with an EARLIER first qualifying season under eight leagues %4d  (%.1f%%)'
      % (len(earlier_in5), 100.0 * len(earlier_in5) / len(pop5)))
tot = sum(g for _, g in earlier_in5)
print('      total earlier season-years gained by group (b)                     %4d'
      % tot)
print('      mean shift among those moved: %.2f seasons' % (tot / max(len(earlier_in5), 1)))
print('  (a)+(b moved) = players whose early-career window changes  %5d  (%.1f%%)'
      % (len(only8) + len(earlier_in5),
         100.0 * (len(only8) + len(earlier_in5)) / len(pop8)))

print('\n=== the same decomposition for high-level players ===')
for lab, grp in (('reference Superstars in U8 pop', pop8 & REF_S),
                 ('reference Elites in U8 pop', pop8 & REF_E),
                 ('Q1 Superstars (74)', {w for w in Q1 if Q1[w] == 'Superstar'}),
                 ('Q1 Elites (374)', {w for w in Q1 if Q1[w] == 'Elite'})):
    o8 = grp - pop5
    mv = [w for w in (grp & pop5) if us(w, U8)[0] < us(w, TOP5)[0]]
    print('  %-32s n=%4d   only-eight-league %3d   starts earlier %3d   total affected %3d (%.1f%%)'
          % (lab, len(grp), len(o8), len(mv), len(o8) + len(mv),
             100.0 * (len(o8) + len(mv)) / max(len(grp), 1)))

# RS1 league composition of the final population
print('\n=== league of Research Season 1, final population ===')
c = collections.Counter()
for w in pop8:
    y1 = us(w, U8)[0]
    for lg in sorted(set(PY[w][y1]) & U8):
        c[lg] += 1
        break
for lg, n in c.most_common():
    print('  %-16s %5d  (%.1f%%)' % (lg, n, 100.0 * n / len(pop8)))
print('  share of the population whose RS1 is in one of the three added leagues: %.1f%%'
      % (100.0 * sum(c[lg] for lg in (NL, PT, CH)) / len(pop8)))

with open(os.path.join(OUT, 't1c_decomposition.csv'), 'w', encoding='utf-8-sig',
          newline='') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['group', 'n_in_U8_population', 'eligible_only_with_eight_leagues',
                 'earlier_first_qualifying_season', 'total_affected', 'pct_affected'])
    for lab, grp in (('whole population', pop8),
                     ('reference Superstars', pop8 & REF_S),
                     ('reference Elites', pop8 & REF_E),
                     ('Q1 Superstars', {w for w in Q1 if Q1[w] == 'Superstar'}),
                     ('Q1 Elites', {w for w in Q1 if Q1[w] == 'Elite'})):
        o8 = grp - pop5
        mv = [w for w in (grp & pop5) if us(w, U8)[0] < us(w, TOP5)[0]]
        wr.writerow([lab, len(grp), len(o8), len(mv), len(o8) + len(mv),
                     round(100.0 * (len(o8) + len(mv)) / max(len(grp), 1), 1)])
print('\nwrote t1c_decomposition.csv')
