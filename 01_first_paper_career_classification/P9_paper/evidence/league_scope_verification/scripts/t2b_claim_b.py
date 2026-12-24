# -*- coding: utf-8 -*-
"""TASK 2 / CLAIM B - does extending DOMESTIC outcome evidence beyond the top five
change any career-class assignment?

Design. The eight-league eligible population (2,101), the research-season clock, the
target window (RS6-10) and every threshold, precedence rule and league-independent
criterion are held FIXED. Only the set of leagues whose DOMESTIC achievements count as
outcome evidence is varied.

  Config 1  domestic evidence = top five                      (the frozen definition)
  Config 2a domestic evidence = top five + Eredivisie + Primeira Liga, for every
            criterion family where comparable data exists
  Config 2b as 2a, and additionally the DOMESTIC PARTICIPATION count (n>=2 target
            seasons) is counted over the same extended universe

Config 1 is recomputed from the frozen substrate as a control and must return
74 / 374 / 1,653 before any extension result is believed.

Not extendable with the data this project holds - reported as limitations, not as zeros:
  * Championship: no award file, no panel season rows, no team clean-sheet rows
  * Team of the Season for the Eredivisie / Primeira Liga: no such selection collected
  * the nine positional performance metric forms: percentile substrate is top-five only
  * club final-standing (top-30% finish): standings file is top-five only
"""
import csv, os, pickle, collections, statistics, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
AUD = os.path.join(BASE, 'research', 'career_population_scope_audit')
DATA = os.path.join(AUD, 'data')
AWD = os.path.join(BASE, 'awards_and_extra_data_collection', 'files')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
sys.path.insert(0, os.path.join(AUD, 'scripts'))
import classlib as CL

TOP5 = {'Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1'}
NL, PT, CH = 'Eredivisie', 'Primeira Liga', 'Championship'
EXT = {NL, PT}
DOM_EXT = TOP5 | EXT
MIN_SHARE_CS = 0.80

FACT = pickle.load(open(os.path.join(DATA, 'g0_evidence.pkl'), 'rb'))['FACT']
NAME = pickle.load(open(os.path.join(DATA, 'g0_evidence.pkl'), 'rb'))['NAME']
EXTRA = pickle.load(open(os.path.join(DATA, 'h1_state.pkl'), 'rb'))['EXTRA']
NAT = pickle.load(open(os.path.join(DATA, 'k1_natural.pkl'), 'rb'))['NAT']
SEAS = pickle.load(open(os.path.join(DATA, 'j1_state.pkl'), 'rb'))['SEAS']
PY = pickle.load(open(os.path.join(DATA, 'e0_season_rows.pkl'), 'rb'))['PY']
FROZEN = {x['wyscout_id']: x['final_class'] for x in csv.DictReader(
    open(os.path.join(DATA, 'verify_q1_player_level.csv'), encoding='utf-8-sig'))}
N = len(FACT)
print('eligible population: %d   frozen classes: %s'
      % (N, dict(collections.Counter(FROZEN.values()))))


def ekey(y):
    return '{:d}/{:02d}'.format(y, (y + 1) % 100)


# ===================================================== Q1 architecture (from VERIFY_Q1)
FORMS = {
    'GK': [('GK-1', lambda d: pc(d, 'Prevented goals per 90') and pc(d, 'clean_sheet_rate'))],
    'DEF': [('DEF-A', lambda d: teamcs(d) and (pc(d, 'Defensive duels won, %')
                                               or pc(d, 'PAdj Interceptions')
                                               or pc(d, 'Aerial duels won, %')
                                               or pc(d, 'Shots blocked per 90'))),
            ('DEF-B', lambda d: pc(d, 'Assists per 90') and (pc(d, 'Key passes per 90')
                                                             or pc(d, 'xA per 90'))),
            ('DEF-D', lambda d: pc(d, 'Aerial duels won, %') and pc(d, 'Aerial duels per 90'))],
    'MID': [('MID-A', lambda d: pc(d, 'Assists per 90') and (pc(d, 'Key passes per 90')
                                                             or pc(d, 'xA per 90'))),
            ('MID-B', lambda d: pc(d, 'Progressive passes per 90')
             and pc(d, 'Accurate passes, %')),
            ('MID-C', lambda d: pc(d, 'Defensive duels won, %')
             and pc(d, 'PAdj Interceptions'))],
    'FWD': [('FWD-A', lambda d: pc(d, 'Goals per 90') and (pc(d, 'Shots per 90')
                                                           or pc(d, 'xG per 90'))),
            ('FWD-B', lambda d: pc(d, 'Assists per 90') and (pc(d, 'Key passes per 90')
                                                             or pc(d, 'xA per 90')))],
}


def pc(d, col, t=75):
    v = d['pct'].get(col)
    return v is not None and v >= t


def teamcs(d, t=75):
    return d['team_cs_pct'] is not None and d['team_cs_pct'] >= t


def row_of(w, y):
    c = []
    for lg in sorted(set(PY[w][y]) & TOP5):
        r = NAT.get((w, ekey(y), lg))
        if r:
            c.append((-(r.get('minutes') or 0), lg, r))
    c.sort(key=lambda z: (z[0], z[1]))
    return c[0][2] if c else None


CONC = {}
for w in FACT:
    yrs = []
    for y in FACT[w]['t5y']:
        d = row_of(w, y)
        if d and any(fn(d) for _, fn in FORMS[FACT[w]['pos']]):
            yrs.append(y)
    CONC[w] = yrs


def mean_min(w):
    v = EXTRA[w]['mean_min']
    return 0.0 if v is None else v


def mkt(f, m):
    return f['best_mv'] is not None and f['best_mv'] <= m


def nteam(w, share):
    n = 0
    for y in FACT[w]['t5y']:
        for r in SEAS.get((w, ekey(y)), [])[:1]:
            if r['share'] >= share and r['TOP30']:
                n += 1
    return n


def pos_pct_mean(f):
    pp = []
    for y, r in f['ranks'].items():
        n = f['pos_n'].get(y)
        if n:
            pp.append(100.0 * r / n)
    return statistics.mean(pp) if pp else None


EK6 = ('GA_ELITE', 'CS_ELITE', 'SCORE_TOP5_ANY', 'ASSIST_TOP_ANY', 'TOTS_ANY',
       'BDOR_YASHIN_LIST')
MVOFF = dict(peak=0, scaled_frac=None)


def classify_q1(w, f, n_dom):
    """the frozen Q1 architecture; n_dom is the DOMESTIC participation count used by
    the ESTABLISHED-A and PERFORMANCE gates (= f['n_t5'] in the frozen definition)"""
    c, d = CL.classify(f, None, MVOFF)
    if c == 'Superstar':
        return 'Superstar', ['SUPERSTAR']
    dr = [k for k in EK6 if k in set(d.get('E', []))]
    if mkt(f, 28) or ((pos_pct_mean(f) or 999) <= 0.60):
        dr.append('MV_ELITE')
    es = []
    if n_dom >= 2 and mean_min(w) >= 0.40 and mkt(f, 70):
        es.append('EST_A_market')
    if nteam(w, 0.50) >= 2 and (mkt(f, 100) or nteam(w, 0.70) >= 2):
        es.append('EST_B_club')
    pf = None
    if n_dom >= 2 and len(CONC[w]) >= 2 and mean_min(w) >= 0.60:
        sup = []
        if f['peak_ga'] and f['peak_ga'] >= 12:
            sup.append('GA>=12')
        if nteam(w, 0.50) >= 2:
            sup.append('top30x2')
        if mean_min(w) >= 0.80:
            sup.append('mean>=80%')
        pf = sup or None
    hits = dr + es + (['PERFORMANCE'] if pf else [])
    return ('Elite' if hits else 'Regular'), hits


print('\n=== CONTROL: Config 1 recomputed from the frozen substrate ===')
C1, H1 = {}, {}
for w, f in FACT.items():
    C1[w], H1[w] = classify_q1(w, f, f['n_t5'])
cc1 = collections.Counter(C1.values())
for lab, got, want in (('Superstar', cc1['Superstar'], 74), ('Elite', cc1['Elite'], 374),
                       ('Regular', cc1['Regular'], 1653)):
    print('  %-10s %5d   expected %5d   %s'
          % (lab, got, want, 'PASS' if got == want else '*** FAIL ***'))
diff = [w for w in FACT if C1[w] != FROZEN[w]]
print('  players differing from the frozen label file: %d   %s'
      % (len(diff), 'PASS' if not diff else '*** FAIL ***'))

# ===================================================== extended domestic evidence
print('\n=== building extended domestic evidence (Eredivisie + Primeira Liga) ===')
panel = [x for x in csv.DictReader(open(os.path.join(DATA, 'panel_player_seasons.csv'),
                                        encoding='utf-8-sig')) if x['qualifying'] == 'Y']
plg = collections.Counter(x['league'] for x in panel)
print('  panel qualifying rows by league: %s' % dict(plg))
print('  Championship rows in the panel : %d  -> no extension possible' % plg[CH])

tm = collections.defaultdict(int)
for x in panel:
    k = (x['league'], x['season'])
    tm[k] = max(tm[k], int(float(x['matches'] or 0)))
CSR = {(x['league'], x['season'], x['club']): x
       for x in csv.DictReader(open(os.path.join(DATA, 'team_clean_sheets.csv'),
                                    encoding='utf-8-sig'))}
print('  team clean-sheet rows for NL/PT: %d'
      % sum(1 for k in CSR if k[0] in EXT))

# per (player, season, league) aggregate, EXT leagues only
AGG = collections.defaultdict(lambda: {'ga': 0, 'min': 0.0, 'club': None})
for x in panel:
    if x['league'] not in EXT:
        continue
    k = (x['wyscout_id'], x['season'], x['league'])
    a = AGG[k]
    a['ga'] = max(a['ga'], int(float(x['ga'] or 0)))
    a['min'] += float(x['minutes'] or 0)
    a['club'] = x['club']

# NEW award evidence from file 09 (same methodology as file 01 for the top five)
NEWTAG = collections.defaultdict(lambda: collections.defaultdict(set))
nrow = 0
for r in csv.DictReader(open(os.path.join(AWD, '09_league_awards_EREDIVISIE_PRIMEIRA.csv'),
                             encoding='utf-8-sig')):
    wid, s, lg, cat, rk, stt = (r['Wyscout_id'].strip(), r['Season'], r['League'],
                                r['Category'], r['Rank'], r['Status'])
    if not wid or lg not in EXT:
        continue
    nrow += 1
    if cat == 'Player of the Season' and stt.startswith(('Winner', 'Joint Winner')):
        NEWTAG[wid]['T5_POTS'].add(s)
    if cat == 'Top Scorer' and rk == '1':
        NEWTAG[wid]['T5_SCORE_LEADER'].add(s)
    if cat == 'Top Scorer' and rk.isdigit() and int(rk) <= 5:
        NEWTAG[wid]['T5_SCORE_TOP5'].add(s)
    if cat == 'Top Assists' and rk == '1':
        NEWTAG[wid]['T5_ASSIST_LEADER'].add(s)
    if cat == 'Top Assists' and rk.isdigit() and int(rk) <= 5:
        NEWTAG[wid]['T5_ASSIST_TOP5'].add(s)
print('  file 09 rows consumed: %d   players carrying new award evidence: %d'
      % (nrow, len(NEWTAG)))

# NEW G+A and clean-sheet evidence from the panel
for (wid, s, lg), a in AGG.items():
    if a['ga'] >= 30:
        NEWTAG[wid]['GA30_T5'].add(s)
    if a['ga'] >= 25:
        NEWTAG[wid]['GA25_T5'].add(s)
    if a['ga'] >= 15:
        NEWTAG[wid]['GA15_T5'].add(s)
    c = CSR.get((lg, s, a['club']))
    if c and c['cs_rank'].isdigit() and int(c['cs_rank']) <= 2:
        avail = tm[(lg, s)] * 90
        if avail and a['min'] >= MIN_SHARE_CS * avail:
            NEWTAG[wid]['CS_TOP2_80PCT_T5'].add(s)
GAEXT = collections.defaultdict(dict)
for (wid, s, lg), a in AGG.items():
    GAEXT[wid][s] = max(GAEXT[wid].get(s, 0), a['ga'])

inpop = sum(1 for w in NEWTAG if w in FACT)
print('  players with ANY new domestic evidence: %d   of them inside the population: %d'
      % (len(NEWTAG), inpop))


def extend(w, f, with_participation):
    """return a FACT copy whose DOMESTIC evidence also counts Eredivisie / Primeira Liga
    target seasons, plus the extended domestic participation count"""
    g = dict(f)
    win = f['win']
    tags = {y: ekey(y) for y in win}
    domy = [y for y in win if set(PY[w][y]) & DOM_EXT]
    new = NEWTAG.get(w, {})
    ev = {k: list(v) for k, v in f['ev'].items()}
    for k in ('T5_POTS', 'T5_SCORE_LEADER', 'T5_SCORE_TOP5', 'T5_ASSIST_LEADER',
              'T5_ASSIST_TOP5', 'GA30_T5', 'GA25_T5', 'GA15_T5', 'CS_TOP2_80PCT_T5'):
        got = new.get(k, set())
        add = [y for y in domy if tags[y] in got and y not in ev[k]]
        if add:
            ev[k] = sorted(ev[k] + add)
    g['ev'] = ev
    gas = dict(f['gas'])
    for y in domy:
        if y not in gas:
            v = GAEXT.get(w, {}).get(tags[y])
            if v is not None:
                gas[y] = v
    g['gas'] = gas
    g['avg_ga'] = round(statistics.mean(gas.values()), 2) if gas else None
    g['peak_ga'] = max(gas.values()) if gas else None
    g['n_ga15'] = sum(1 for v in gas.values() if v >= 15)
    g['n_ga25'] = sum(1 for v in gas.values() if v >= 25)
    g['n_ga30'] = sum(1 for v in gas.values() if v >= 30)
    g['cs_seasons'] = sorted(set(f['cs_seasons']) | set(ev['CS_TOP2_80PCT_T5']))
    return g, (len(domy) if with_participation else f['n_t5']), domy


for cfgname, wp in (('Config 2a  evidence only', False),
                    ('Config 2b  evidence + participation count', True)):
    C2, H2 = {}, {}
    nmoved_ev = 0
    for w, f in FACT.items():
        g, nd, domy = extend(w, f, wp)
        if g['ev'] != f['ev'] or g['gas'] != f['gas']:
            nmoved_ev += 1
        C2[w], H2[w] = classify_q1(w, g, nd)
    cc2 = collections.Counter(C2.values())
    chg = [w for w in FACT if C2[w] != C1[w]]
    print('\n=== %s ===' % cfgname)
    print('  players whose evidence set actually changed : %d' % nmoved_ev)
    print('  Superstar %d (%+d)   Elite %d (%+d)   Regular %d (%+d)'
          % (cc2['Superstar'], cc2['Superstar'] - cc1['Superstar'],
             cc2['Elite'], cc2['Elite'] - cc1['Elite'],
             cc2['Regular'], cc2['Regular'] - cc1['Regular']))
    print('  players whose FINAL CLASS changed          : %d' % len(chg))
    mig = collections.Counter('%s -> %s' % (C1[w], C2[w]) for w in chg)
    for k, v in sorted(mig.items()):
        print('     %-24s %d' % (k, v))
    for w in sorted(chg, key=lambda z: NAME.get(z, z)):
        print('     %-28s %-4s  %-9s -> %-9s   gained: %s'
              % (NAME.get(w, w), FACT[w]['pos'], C1[w], C2[w],
                 ';'.join(sorted(set(H2[w]) - set(H1[w]))) or '-'))
    if cfgname.startswith('Config 2a'):
        SAVE = (C2, H2, cc2, chg, nmoved_ev)

# ---- how much new evidence was actually added, by criterion family
print('\n=== additional eligible achievement evidence, by criterion family ===')
rows = []
tot_pl = set()
for k in ('T5_POTS', 'T5_SCORE_LEADER', 'T5_SCORE_TOP5', 'T5_ASSIST_LEADER',
          'T5_ASSIST_TOP5', 'GA30_T5', 'GA25_T5', 'GA15_T5', 'CS_TOP2_80PCT_T5'):
    npl = nse = 0
    for w, f in FACT.items():
        g, _, _ = extend(w, f, False)
        a = len(g['ev'][k]) - len(f['ev'][k])
        if a > 0:
            npl += 1
            nse += a
            tot_pl.add(w)
    rows.append((k, npl, nse))
    print('  %-20s players +%-4d  player-seasons +%d' % (k, npl, nse))
print('  distinct players receiving any new domestic evidence: %d' % len(tot_pl))

with open(os.path.join(OUT, 't2b_table_b.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['measure', 'config1_top5_domestic', 'config2a_eight_league_domestic',
                 'difference'])
    C2, H2, cc2, chg, nmoved = SAVE
    for lab, a, b in (('Superstar classifications', cc1['Superstar'], cc2['Superstar']),
                      ('Elite classifications', cc1['Elite'], cc2['Elite']),
                      ('Regular classifications', cc1['Regular'], cc2['Regular'])):
        wr.writerow([lab, a, b, b - a])
    wr.writerow(['Players whose final class changed', 0, len(chg), len(chg)])
    wr.writerow(['Players with additional eligible achievement evidence', 0,
                 len(tot_pl), len(tot_pl)])
with open(os.path.join(OUT, 't2b_new_evidence_by_family.csv'), 'w',
          encoding='utf-8-sig', newline='') as fh:
    wr = csv.writer(fh, lineterminator='\n')
    wr.writerow(['criterion_family', 'players_gaining_evidence', 'player_seasons_added'])
    wr.writerows(rows)
print('\nwrote t2b_table_b.csv, t2b_new_evidence_by_family.csv')
