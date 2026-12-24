# -*- coding: utf-8 -*-
"""TASK 1 - input-universe coverage: Top Five (O5) vs the eight-league universe (U8).

Independent recomputation. Reads only frozen substrate:
  data/e0_season_rows.pkl   qualifying senior season rows (>=450', 2015/16-2025/26)
  data/d2_state.pkl         REF = all-senior-career reference benchmark classes
Writes only into this verification folder. Nothing frozen is touched.
"""
import csv, os, pickle, collections, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
DATA = os.path.join(BASE, 'research', 'career_population_scope_audit', 'data')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

TOP5 = frozenset({'Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1'})
NL, PT, CH = 'Eredivisie', 'Primeira Liga', 'Championship'
O7 = frozenset(TOP5 | {NL, PT})
U8 = frozenset(TOP5 | {NL, PT, CH})
MIN_SEASONS = 6

e0 = pickle.load(open(os.path.join(DATA, 'e0_season_rows.pkl'), 'rb'))
PY, NAME, PPOS = e0['PY'], e0['NAME'], e0['PPOS']
REF = pickle.load(open(os.path.join(DATA, 'd2_state.pkl'), 'rb'))['REF']

REF_S = {w for w, c in REF.items() if c == 'Superstar'}
REF_E = {w for w, c in REF.items() if c == 'Elite'}
print('reference benchmark (all-senior-career chronology): %d Superstars, %d Elites'
      % (len(REF_S), len(REF_E)))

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


def elig(w, U):
    return len(useasons(w, U)) >= MIN_SEASONS


CFG = [('A: top five only', TOP5), ('O7: + Eredivisie + Primeira Liga', O7),
       ('B: all eight leagues', U8)]

print('\n=== validation gates ===')
n5 = sum(1 for w in LY if elig(w, TOP5))
n7 = sum(1 for w in LY if elig(w, O7))
n8 = sum(1 for w in LY if elig(w, U8))
for lab, got, want in (('O5 eligible', n5, 1324), ('O7 eligible', n7, 1685),
                       ('U8 eligible', n8, 2101)):
    print('  %-16s %6d  expected %6d  %s' % (lab, got, want,
                                             'PASS' if got == want else '*** FAIL ***'))

print('\n=== TABLE A: early-career input coverage ===')
rows = []
for lab, U in CFG:
    es = {w for w in LY if elig(w, U)}
    s, e = es & REF_S, es & REF_E
    rows.append((lab, len(es), len(s), 100.0 * len(s) / len(REF_S),
                 len(e), 100.0 * len(e) / len(REF_E), es, s, e))
    print('  %-34s eligible %5d   refS %3d/%d = %5.1f%%   refE %3d/%d = %5.1f%%'
          % (lab, len(es), len(s), len(REF_S), 100.0 * len(s) / len(REF_S),
             len(e), len(REF_E), 100.0 * len(e) / len(REF_E)))
A, _, B = rows
print('  %-34s eligible %+5d   refS %+3d = %+5.1fpp      refE %+3d = %+5.1fpp'
      % ('DIFFERENCE B - A', B[1] - A[1], B[2] - A[2], B[3] - A[3],
         B[4] - A[4], B[5] - A[5]))

rec_s = sorted(B[7] - A[7], key=lambda w: NAME.get(w, w))
rec_e = sorted(B[8] - A[8], key=lambda w: NAME.get(w, w))
print('\n  reference Superstars recovered by the three additional leagues (%d):' % len(rec_s))
for w in rec_s:
    d = {lg: sorted(ys) for lg, ys in LY[w].items()}
    extra = {lg: len(d[lg]) for lg in (NL, PT, CH) if lg in d}
    print('    %-26s %-4s  seasons in TOP5=%d  in U8=%d   via %s'
          % (NAME.get(w, w), PPOS.get(w, ''), len(useasons(w, TOP5)),
             len(useasons(w, U8)), extra))
print('\n  reference Elites recovered (%d): %s'
      % (len(rec_e), '; '.join(NAME.get(w, w) for w in rec_e)))

print('\n=== earlier observed qualifying seasons, within the U8 population ===')
pop = sorted({w for w in LY if elig(w, U8)})
earlier = []
no5 = []
for w in pop:
    y8 = useasons(w, U8)
    y5 = useasons(w, TOP5)
    f8 = y8[0]
    f5 = y5[0] if y5 else None
    if f5 is None:
        no5.append(w)
    elif f8 < f5:
        earlier.append((w, f8, f5, f5 - f8))
print('  U8 population                                        %5d' % len(pop))
print('  with an EARLIER first qualifying season under U8      %5d  (%.1f%%)'
      % (len(earlier), 100.0 * len(earlier) / len(pop)))
print('  with NO qualifying top-five season at all             %5d  (%.1f%%)'
      % (len(no5), 100.0 * len(no5) / len(pop)))
gaps = collections.Counter(g for _, _, _, g in earlier)
print('  distribution of the shift (seasons earlier): %s'
      % dict(sorted(gaps.items())))
tot_shift = sum(g for _, _, _, g in earlier)
print('  mean shift among those moved: %.2f seasons; total %d season-years'
      % (tot_shift / max(len(earlier), 1), tot_shift))

print('\n=== RS1-5 input seasons supplied by each added league (U8 clock) ===')
print('  %-16s %10s %10s %10s' % ('league', 'players', 'seasons', 'is_RS1'))
for lg in (NL, PT, CH):
    npl = nse = nrs1 = 0
    for w in pop:
        ys = useasons(w, U8)
        idx = {y: i + 1 for i, y in enumerate(ys)}
        here = sorted(LY[w].get(lg, set()) & set(ys))
        if not here:
            continue
        early = [y for y in here if idx[y] <= 5]
        if early:
            npl += 1
            nse += len(early)
        if idx[here[0]] == 1:
            nrs1 += 1
    print('  %-16s %10d %10d %10d' % (lg, npl, nse, nrs1))

print('\n=== the same, restricted to reference high-level players (S or E) ===')
HIGH = REF_S | REF_E
popH = [w for w in pop if w in HIGH]
print('  reference high-level players inside the U8 population: %d' % len(popH))
for lg in (NL, PT, CH):
    npl = nse = nrs1 = 0
    for w in popH:
        ys = useasons(w, U8)
        idx = {y: i + 1 for i, y in enumerate(ys)}
        here = sorted(LY[w].get(lg, set()) & set(ys))
        if not here:
            continue
        early = [y for y in here if idx[y] <= 5]
        if early:
            npl += 1
            nse += len(early)
        if idx[here[0]] == 1:
            nrs1 += 1
    print('  %-16s players %3d   RS1-5 seasons %3d   is RS1 for %3d' % (lg, npl, nse, nrs1))

with open(os.path.join(OUT, 't1_table_a.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['configuration', 'n_leagues', 'eligible_players',
                 'ref_superstars_covered', 'ref_superstar_denominator',
                 'ref_superstar_coverage_pct', 'ref_elites_covered',
                 'ref_elite_denominator', 'ref_elite_coverage_pct'])
    for (lab, U), r in zip(CFG, rows):
        wr.writerow([lab, len(U), r[1], r[2], len(REF_S), round(r[3], 1),
                     r[4], len(REF_E), round(r[5], 1)])
with open(os.path.join(OUT, 't1_earlier_first_season.csv'), 'w',
          encoding='utf-8-sig', newline='') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['wyscout_id', 'player', 'position', 'reference_class',
                 'first_qualifying_year_U8', 'first_qualifying_year_TOP5',
                 'seasons_earlier', 'first_league_U8'])
    for w, f8, f5, g in sorted(earlier, key=lambda z: (-z[3], NAME.get(z[0], z[0]))):
        wr.writerow([w, NAME.get(w, w), PPOS.get(w, ''), REF.get(w, 'Regular'),
                     f8, f5, g, '|'.join(sorted(PY[w][f8]))])
with open(os.path.join(OUT, 't1_recovered_reference_players.csv'), 'w',
          encoding='utf-8-sig', newline='') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['wyscout_id', 'player', 'position', 'reference_class',
                 'qualifying_seasons_TOP5', 'qualifying_seasons_U8',
                 'eredivisie', 'primeira_liga', 'championship'])
    for w in rec_s + rec_e:
        wr.writerow([w, NAME.get(w, w), PPOS.get(w, ''), REF[w],
                     len(useasons(w, TOP5)), len(useasons(w, U8)),
                     len(LY[w].get(NL, ())), len(LY[w].get(PT, ())),
                     len(LY[w].get(CH, ()))])
print('\nwrote t1_table_a.csv, t1_earlier_first_season.csv, t1_recovered_reference_players.csv')
