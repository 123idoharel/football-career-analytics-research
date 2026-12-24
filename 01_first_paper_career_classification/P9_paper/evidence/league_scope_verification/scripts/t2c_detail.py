# -*- coding: utf-8 -*-
"""t2c - detail behind the Claim B result: which criterion promotes each changed player,
whether any player LOSES a class, and which added league supplies the evidence.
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
NL, PT = 'Eredivisie', 'Primeira Liga'
EXT = {NL, PT}
DOM_EXT = TOP5 | EXT
MVOFF = dict(peak=0, scaled_frac=None)

g0 = pickle.load(open(os.path.join(DATA, 'g0_evidence.pkl'), 'rb'))
FACT, NAME = g0['FACT'], g0['NAME']
PY = pickle.load(open(os.path.join(DATA, 'e0_season_rows.pkl'), 'rb'))['PY']
ekey = lambda y: '{:d}/{:02d}'.format(y, (y + 1) % 100)

panel = [x for x in csv.DictReader(open(os.path.join(DATA, 'panel_player_seasons.csv'),
                                        encoding='utf-8-sig')) if x['qualifying'] == 'Y']
tm = collections.defaultdict(int)
for x in panel:
    tm[(x['league'], x['season'])] = max(tm[(x['league'], x['season'])],
                                         int(float(x['matches'] or 0)))
CSR = {(x['league'], x['season'], x['club']): x
       for x in csv.DictReader(open(os.path.join(DATA, 'team_clean_sheets.csv'),
                                    encoding='utf-8-sig'))}
AGG = collections.defaultdict(lambda: {'ga': 0, 'min': 0.0, 'club': None})
for x in panel:
    if x['league'] not in EXT:
        continue
    a = AGG[(x['wyscout_id'], x['season'], x['league'])]
    a['ga'] = max(a['ga'], int(float(x['ga'] or 0)))
    a['min'] += float(x['minutes'] or 0)
    a['club'] = x['club']

# new tags, with the supplying league recorded
NEWTAG = collections.defaultdict(lambda: collections.defaultdict(set))
SRC = collections.defaultdict(set)
for r in csv.DictReader(open(os.path.join(AWD, '09_league_awards_EREDIVISIE_PRIMEIRA.csv'),
                             encoding='utf-8-sig')):
    wid, s, lg, cat, rk, stt = (r['Wyscout_id'].strip(), r['Season'], r['League'],
                                r['Category'], r['Rank'], r['Status'])
    if not wid or lg not in EXT:
        continue
    def A(k):
        NEWTAG[wid][k].add(s)
        SRC[(wid, k, s)].add(lg)
    if cat == 'Player of the Season' and stt.startswith(('Winner', 'Joint Winner')):
        A('T5_POTS')
    if cat == 'Top Scorer' and rk == '1':
        A('T5_SCORE_LEADER')
    if cat == 'Top Scorer' and rk.isdigit() and int(rk) <= 5:
        A('T5_SCORE_TOP5')
    if cat == 'Top Assists' and rk == '1':
        A('T5_ASSIST_LEADER')
    if cat == 'Top Assists' and rk.isdigit() and int(rk) <= 5:
        A('T5_ASSIST_TOP5')
for (wid, s, lg), a in AGG.items():
    for thr, k in ((30, 'GA30_T5'), (25, 'GA25_T5'), (15, 'GA15_T5')):
        if a['ga'] >= thr:
            NEWTAG[wid][k].add(s)
            SRC[(wid, k, s)].add(lg)
    c = CSR.get((lg, s, a['club']))
    if c and c['cs_rank'].isdigit() and int(c['cs_rank']) <= 2:
        avail = tm[(lg, s)] * 90
        if avail and a['min'] >= 0.80 * avail:
            NEWTAG[wid]['CS_TOP2_80PCT_T5'].add(s)
            SRC[(wid, 'CS_TOP2_80PCT_T5', s)].add(lg)
GAEXT = collections.defaultdict(dict)
for (wid, s, lg), a in AGG.items():
    GAEXT[wid][s] = max(GAEXT[wid].get(s, 0), a['ga'])

DOMK = ('T5_POTS', 'T5_SCORE_LEADER', 'T5_SCORE_TOP5', 'T5_ASSIST_LEADER',
        'T5_ASSIST_TOP5', 'GA30_T5', 'GA25_T5', 'GA15_T5', 'CS_TOP2_80PCT_T5')


def extend(w, f):
    g = dict(f)
    tags = {y: ekey(y) for y in f['win']}
    domy = [y for y in f['win'] if set(PY[w][y]) & DOM_EXT]
    new = NEWTAG.get(w, {})
    ev = {k: list(v) for k, v in f['ev'].items()}
    added = {}
    for k in DOMK:
        got = new.get(k, set())
        a = [y for y in domy if tags[y] in got and y not in ev[k]]
        if a:
            ev[k] = sorted(ev[k] + a)
            added[k] = a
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
    return g, added


print('=== the four Regular -> Superstar promotions: exact route ===')
prom = []
for w, f in FACT.items():
    g, added = extend(w, f)
    c1, d1 = CL.classify(f, None, MVOFF)
    c2, d2 = CL.classify(g, None, MVOFF)
    if c2 == 'Superstar' and c1 != 'Superstar':
        prom.append((w, d1, d2, added))
for w, d1, d2, added in sorted(prom, key=lambda z: NAME.get(z[0], z[0])):
    f = FACT[w]
    print('  %-26s %-4s  target window %s' % (NAME.get(w, w), f['pos'],
                                              [ekey(y) for y in f['win']]))
    print('      frozen:   primaries %s  counted secondaries %s' % (d1['P'] or '-', d1['S'] or '-'))
    print('      extended: primaries %s  counted secondaries %s' % (d2['P'] or '-', d2['S'] or '-'))
    for k, ys in added.items():
        for y in ys:
            print('      new evidence  %-18s %s   from %s'
                  % (k, ekey(y), '/'.join(sorted(SRC[(w, k, ekey(y))]))))

print('\n=== direction check: does any player LOSE evidence or a class? ===')
lost_ev = lost_cls = 0
for w, f in FACT.items():
    g, added = extend(w, f)
    for k in DOMK:
        if set(f['ev'][k]) - set(g['ev'][k]):
            lost_ev += 1
    # a criterion that fires in config 1 but not config 2 (e.g. mean-G+A denominator)
    _, d1 = CL.classify(f, None, MVOFF)
    _, d2 = CL.classify(g, None, MVOFF)
    if set(d1['E']) - set(d2['E']) or set(d1['P']) - set(d2['P']):
        lost_cls += 1
        print('  criterion lost: %-26s %s -> %s' % (NAME.get(w, w),
                                                    sorted(set(d1['E']) | set(d1['P'])),
                                                    sorted(set(d2['E']) | set(d2['P']))))
print('  players losing any evidence season : %d' % lost_ev)
print('  players losing any fired criterion : %d' % lost_cls)

print('\n=== which added league supplies the decisive evidence (28 changed players) ===')
cnt = collections.Counter()
for w, f in FACT.items():
    g, added = extend(w, f)
    if not added:
        continue
    lgs = set()
    for k, ys in added.items():
        for y in ys:
            lgs |= SRC[(w, k, ekey(y))]
    cnt['+'.join(sorted(lgs))] += 1
print('  players with new evidence by supplying league: %s' % dict(cnt))
