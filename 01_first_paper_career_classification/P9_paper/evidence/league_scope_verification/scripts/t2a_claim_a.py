# -*- coding: utf-8 -*-
"""TASK 2 / CLAIM A - do top-five leagues cover 100% of the relevant Superstars?

Three distinct populations are reported separately, because the claim is only true of
some of them:
  P1  the 74 Superstars of the frozen Q1 study population (n = 2,101)
  P2  the 81 reference-benchmark Superstars (all-senior-career chronology)
  P3  the whole corpus: every player with ZERO qualifying top-five season

And two distinct time windows, which must not be conflated:
  W1  anywhere in the player's observed eight-league career (RS1..RSlast)
  W2  inside the outcome window only (research seasons 6-10)

Reads frozen substrate only; writes into this verification folder.
"""
import csv, os, pickle, collections, statistics, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
DATA = os.path.join(BASE, 'research', 'career_population_scope_audit', 'data')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

TOP5 = {'Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1'}
NL, PT, CH = 'Eredivisie', 'Primeira Liga', 'Championship'
U8 = frozenset(TOP5 | {NL, PT, CH})
FLOOR = 20

e0 = pickle.load(open(os.path.join(DATA, 'e0_season_rows.pkl'), 'rb'))
ROWS, PY, NAME, PPOS = e0['ROWS'], e0['PY'], e0['NAME'], e0['PPOS']
st = pickle.load(open(os.path.join(DATA, 'labels_state.pkl'), 'rb'))
E, POSD = st['E'], st['POS']
mv = pickle.load(open(os.path.join(DATA, 'mv_world_index_v2.pkl'), 'rb'))
REF = pickle.load(open(os.path.join(DATA, 'd2_state.pkl'), 'rb'))['REF']
FACT = pickle.load(open(os.path.join(DATA, 'g0_evidence.pkl'), 'rb'))['FACT']
Q1 = {x['wyscout_id']: x for x in csv.DictReader(
    open(os.path.join(DATA, 'verify_q1_player_level.csv'), encoding='utf-8-sig'))}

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


def posof(w):
    return POSD.get(w) or PPOS.get(w) or 'MID'


def ekey(y):
    return '{:d}/{:02d}'.format(y, (y + 1) % 100)


def mvkey(y):
    return '{:02d}-{:02d}'.format(y % 100, (y + 1) % 100)


print('=== P1: the 74 Superstars of the frozen Q1 population (n = 2,101) ===')
cc = collections.Counter(x['final_class'] for x in Q1.values())
print('  frozen class counts: %s' % dict(cc))
assert cc['Superstar'] == 74 and cc['Elite'] == 374 and cc['Regular'] == 1653

for cls in ('Superstar', 'Elite', 'Regular'):
    pool = [w for w, x in Q1.items() if x['final_class'] == cls]
    # W1 - anywhere in the observed eight-league career
    w1 = sum(1 for w in pool if LY[w].keys() & TOP5)
    # W2 - inside the outcome window (research seasons 6-10)
    w2 = sum(1 for w in pool if int(Q1[w]['n_top5_target_seasons']) >= 1)
    w2b = sum(1 for w in pool if int(Q1[w]['n_top5_target_seasons']) >= 2)
    print('  %-10s n=%4d   >=1 top-five season ANYWHERE %4d (%6.2f%%)   '
          '>=1 in RS6-10 %4d (%6.2f%%)   >=2 in RS6-10 %4d (%6.2f%%)'
          % (cls, len(pool), w1, 100.0 * w1 / len(pool), w2, 100.0 * w2 / len(pool),
             w2b, 100.0 * w2b / len(pool)))

ss = [w for w, x in Q1.items() if x['final_class'] == 'Superstar']
nz = [w for w in ss if int(Q1[w]['n_top5_target_seasons']) == 0]
print('  Superstars with ZERO top-five season in RS6-10: %d  %s'
      % (len(nz), '; '.join(NAME.get(w, w) for w in nz)))
nz1 = [w for w in ss if not (LY[w].keys() & TOP5)]
print('  Superstars with ZERO top-five season anywhere : %d' % len(nz1))
print('  distribution of n_top5_target_seasons among the 74: %s'
      % dict(sorted(collections.Counter(
          int(Q1[w]['n_top5_target_seasons']) for w in ss).items())))

print('\n=== P2: the 81 reference-benchmark Superstars (all-senior chronology) ===')
REF_S = {w for w, c in REF.items() if c == 'Superstar'}
REF_E = {w for w, c in REF.items() if c == 'Elite'}
print('  reference Superstars %d, reference Elites %d' % (len(REF_S), len(REF_E)))
for lab, pool in (('Superstar', REF_S), ('Elite', REF_E)):
    w1 = sum(1 for w in pool if LY[w].keys() & TOP5)
    print('  %-10s n=%4d   with >=1 qualifying top-five season ANYWHERE %4d (%6.2f%%)'
          % (lab, len(pool), w1, 100.0 * w1 / len(pool)))
    miss = [w for w in pool if not (LY[w].keys() & TOP5)]
    if miss:
        print('      without any: %s' % '; '.join(NAME.get(w, w) for w in miss))

print('\n=== P3: corpus-wide - players with zero qualifying top-five seasons ===')
print('  replicating f1_final_population.py, zero-Top-Five audit')
TEAMCS = {(x['league'], x['season'], x['club']): x
          for x in csv.DictReader(open(os.path.join(DATA, 'team_clean_sheets.csv'),
                                       encoding='utf-8-sig'))}
panel = [x for x in csv.DictReader(open(os.path.join(DATA, 'panel_player_seasons.csv'),
                                        encoding='utf-8-sig')) if x['qualifying'] == 'Y']
tm = collections.defaultdict(int)
for x in panel:
    k = (x['league'], x['season'])
    tm[k] = max(tm[k], int(float(x['matches'] or 0)))
T5F = collections.defaultdict(dict)
for x in panel:
    if x['league'] not in TOP5:
        continue
    r = T5F[x['wyscout_id']].setdefault(x['season'], {'ga': 0, 'min': 0.0, 'clubs': [],
                                                      'avail': 0})
    r['ga'] = max(r['ga'], int(float(x['ga'] or 0)))
    r['min'] += float(x['minutes'] or 0)
    r['clubs'].append((x['league'], x['club']))
    r['avail'] = max(r['avail'], tm[(x['league'], x['season'])] * 90)


def classify(w, years, pos):
    """verbatim frozen definition (f1_final_population.py)"""
    tags = [ekey(y) for y in years]
    t5y = [y for y in years if set(PY.get(w, {}).get(y, {})) & TOP5]
    t5 = [ekey(y) for y in t5y]
    e = E.get(w, {})
    g = lambda c: set(e.get(c, ())) & set(tags)
    d = lambda c: set(e.get(c, ())) & set(t5)
    att = pos in ('MID', 'FWD')
    gk, gkdef = pos == 'GK', pos in ('GK', 'DEF')
    P = {}
    P['BDOR_OR_YASHIN_WIN'] = bool(g('YASHIN_WINNER') if gk else g('BDOR_WINNER'))
    P['FIFPRO_XI'] = bool(g('FIFPRO_XI'))
    P['T5_TOTS_2X'] = len(d('T5_TOTS')) >= 2
    P['UCL_TOTS_2X'] = len(g('UCL_TOTS')) >= 2
    P['POTS_T5_OR_UCL'] = bool(d('T5_POTS') | g('UCL_POTS'))
    P['UCL_SCORE_LEADER_2X'] = att and len(g('UCL_SCORE_LEADER')) >= 2
    P['GOLDEN_SHOE'] = att and bool(g('GOLDEN_SHOE'))
    S = {}
    S['TOTS_ANY'] = bool(d('T5_TOTS') | g('UCL_TOTS'))
    S['MAJOR_AWARD_RANK'] = bool(g('YASHIN_TOP3') if gk else g('BDOR_TOP5'))
    S['MV_STANDING'] = bool(g('MV_TOP10_WORLD') | g('MV_TOP3_POS'))
    ga30, ga25 = d('GA30_T5'), d('GA25_T5')
    S['GA_HIGH_PRODUCTION'] = att and (len(ga30) >= 1 or len(ga25) >= 2)
    S['T5_SCORE_LEADER_2X'] = att and len(d('T5_SCORE_LEADER')) >= 2
    S['T5_ASSIST_LEADER_2X'] = att and len(d('T5_ASSIST_LEADER')) >= 2
    S['CS_TOP2_TWICE'] = gkdef and len(d('CS_TOP2_80PCT_T5')) >= 2
    cS = dict(S)
    if (P['T5_TOTS_2X'] or P['UCL_TOTS_2X']) and cS['TOTS_ANY']:
        cS['TOTS_ANY'] = False
    if P['BDOR_OR_YASHIN_WIN'] and cS['MAJOR_AWARD_RANK']:
        cS['MAJOR_AWARD_RANK'] = False
    if sum(P.values()) >= 1 or sum(cS.values()) >= 2:
        return 'Superstar', [k for k, v in P.items() if v] + [k for k, v in cS.items() if v]
    ranks, pn = [], []
    for y in years:
        m = mv.get(mvkey(y), {})
        r = m.get('pos', {}).get(w)
        if r:
            ranks.append(r)
            pn.append(m.get('pos_n', {}).get(m.get('pos_of', {}).get(w, pos), 0))
    best = min(ranks) if ranks else None
    avg = round(statistics.mean(ranks), 1) if ranks else None
    th = [max(FLOOR, round(0.005 * x)) for x in pn if x]
    thr = round(statistics.mean(th), 1) if th else None
    scaled = (avg is not None and thr is not None and avg <= thr)
    gas = [T5F.get(w, {}).get(ekey(y), {}).get('ga', 0) for y in t5y]
    csn = 0
    for y in t5y:
        rec = T5F.get(w, {}).get(ekey(y))
        if not rec or not rec['avail']:
            continue
        sh = rec['min'] / rec['avail']
        for lg, cl in rec['clubs']:
            t = TEAMCS.get((lg, ekey(y), cl))
            if t and t['cs_rank'].isdigit() and int(t['cs_rank']) <= 2 and sh >= 0.80:
                csn += 1
                break
    EL = {}
    EL['GA_ELITE'] = bool(att and (sum(1 for x in gas if x >= 15) >= 2
                                   or (gas and statistics.mean(gas) >= 15)))
    EL['MV_ELITE'] = bool((best is not None and best <= 25) or scaled)
    EL['CS_ELITE'] = gkdef and csn >= 2
    EL['SCORE_TOP5_ANY'] = bool(att and (d('T5_SCORE_TOP5') | g('UCL_SCORE_TOP5')))
    EL['ASSIST_TOP_ANY'] = bool(att and (d('T5_ASSIST_TOP5') | g('UCL_ASSIST_TOP2')))
    EL['TOTS_ANY'] = bool(d('T5_TOTS') | g('UCL_TOTS'))
    EL['BDOR_YASHIN_LIST'] = bool(g('YASHIN_LIST' if gk else 'BDOR_LIST'))
    if sum(EL.values()) >= 1:
        return 'Elite', [k for k, v in EL.items() if v]
    return 'Regular', []


allsen = frozenset({r[2] for r in ROWS})
zero = 0
zs, ze = [], []
for w in LY:
    if LY[w].keys() & TOP5:
        continue
    zero += 1
    ys = useasons(w, allsen)
    if not ys:
        continue
    c, det = classify(w, ys, posof(w))
    if c == 'Superstar':
        zs.append((w, det))
    elif c == 'Elite':
        ze.append((w, det))
print('  players with NO qualifying top-five season 2015/16-2025/26 : %d  (expected 144,242  %s)'
      % (zero, 'PASS' if zero == 144242 else '*** FAIL ***'))
print('  of those, Superstar on the WHOLE-CAREER window             : %d  (expected 0   %s)'
      % (len(zs), 'PASS' if len(zs) == 0 else '*** FAIL ***'))
print('  of those, Elite on the WHOLE-CAREER window                 : %d  (expected 12  %s)'
      % (len(ze), 'PASS' if len(ze) == 12 else '*** FAIL ***'))
print('  Elite criteria breakdown: %s'
      % dict(collections.Counter(c for _, d in ze for c in d)))

with open(os.path.join(OUT, 't2a_claim_a.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['population', 'class', 'n', 'with_top5_anywhere', 'pct_anywhere',
                 'with_top5_in_RS6_10', 'pct_in_RS6_10'])
    for cls in ('Superstar', 'Elite', 'Regular'):
        pool = [w for w, x in Q1.items() if x['final_class'] == cls]
        w1 = sum(1 for w in pool if LY[w].keys() & TOP5)
        w2 = sum(1 for w in pool if int(Q1[w]['n_top5_target_seasons']) >= 1)
        wr.writerow(['Q1 study population (2101)', cls, len(pool), w1,
                     round(100.0 * w1 / len(pool), 2), w2, round(100.0 * w2 / len(pool), 2)])
    for lab, pool in (('Superstar', REF_S), ('Elite', REF_E)):
        w1 = sum(1 for w in pool if LY[w].keys() & TOP5)
        wr.writerow(['reference benchmark (81/294)', lab, len(pool), w1,
                     round(100.0 * w1 / len(pool), 2), '', ''])
    wr.writerow(['corpus zero-top-five group', 'Superstar', zero, 0, 0.0, '', ''])
    wr.writerow(['corpus zero-top-five group', 'Elite', zero, len(ze),
                 round(100.0 * len(ze) / zero, 5), '', ''])
print('\nwrote t2a_claim_a.csv')
