# -*- coding: utf-8 -*-
"""STAGE 1 / s08 - Career Classification, Version B: the outcome window re-run per input depth.

The approved classification mechanism is re-run, not re-invented. The evidence substrate of
g0_evidence_substrate.py and the classifier of classlib.py are reused verbatim; the ONLY thing that
changes is the outcome window:

    Version A  : window = ys[5:10]  (RS6-RS10, fixed), eligibility len(ys) >= 6
    Version B H: window = ys[H:H+5] (the five qualifying seasons after the input depth,
                 which is the five-season cap), eligibility len(ys) >= H + 3

where ys is the player's ordered list of qualifying seasons in the frozen eight-league universe.
Reproducing Version A under this same code is the control: it must return the frozen 2,101 and the
frozen class counts, or the re-run is not the approved mechanism.

Output: data/_core/s08_classB_labels.parquet (one row per player per depth, both versions)
READ-ONLY on every source.
"""
import os, sys, csv, json, pickle, hashlib, datetime, collections, statistics
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
AUD  = os.path.join(ROOT, 'research', 'career_population_scope_audit')
DATA = os.path.join(AUD, 'data')
sys.path.insert(0, os.path.join(AUD, 'scripts'))
import classlib                                                     # the approved classifier
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's08_classification_b.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'checks': [], 'findings': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-40s %9s %s" % (n, F(g), '' if e is None else '[published %s]%s'
                          % (F(e), '' if g == e else '  <-- DIFF')))

TOP5 = {'Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1'}
U8 = frozenset(TOP5 | {'Eredivisie', 'Primeira Liga', 'Championship'})
FLOOR, MIN_SHARE_CS = 20, 0.80

# ---------------------------------------------------------------- the approved substrate, verbatim
e0 = pickle.load(open(os.path.join(DATA, 'e0_season_rows.pkl'), 'rb'))
PY, NAME, PPOS, BIRTH = e0['PY'], e0['NAME'], e0['PPOS'], e0['DOB']
st = pickle.load(open(os.path.join(DATA, 'labels_state.pkl'), 'rb'))
E, POSD = st['E'], st['POS']
mv = pickle.load(open(os.path.join(DATA, 'mv_world_index_v2.pkl'), 'rb'))
REF = pickle.load(open(os.path.join(DATA, 'd2_state.pkl'), 'rb'))['REF']
# the frozen Elite architecture's own season-keyed inputs (VERIFY_Q1.py). Both are keyed on
# (player, season), so neither depends on which window is being scored.
SEAS = pickle.load(open(os.path.join(DATA, 'j1_state.pkl'), 'rb'))['SEAS']
NAT  = pickle.load(open(os.path.join(DATA, 'k1_natural.pkl'), 'rb'))['NAT']
panel = [x for x in csv.DictReader(open(os.path.join(DATA, 'panel_player_seasons.csv'),
                                        encoding='utf-8-sig')) if x['qualifying'] == 'Y']
TEAMCS = {(x['league'], x['season'], x['club']): x
          for x in csv.DictReader(open(os.path.join(DATA, 'team_clean_sheets.csv'),
                                       encoding='utf-8-sig'))}
chk('panel_qualifying_rows', len(panel)); chk('players_with_any_event', len(E))
team_matches = collections.defaultdict(int)
for x in panel:
    k = (x['league'], x['season'])
    team_matches[k] = max(team_matches[k], int(float(x['matches'] or 0)))

ekey  = lambda y: '{:d}/{:02d}'.format(y, (y + 1) % 100)
mvkey = lambda y: '{:02d}-{:02d}'.format(y % 100, (y + 1) % 100)
posof = lambda w: POSD.get(w) or PPOS.get(w) or 'MID'

T5F = collections.defaultdict(dict)
for x in panel:
    if x['league'] not in TOP5: continue
    r = T5F[x['wyscout_id']].setdefault(x['season'], {'ga': 0, 'g': 0, 'a': 0, 'min': 0.0,
                                                      'clubs': [], 'avail': 0, 'lg': set()})
    r['ga'] = max(r['ga'], int(float(x['ga'] or 0)))
    r['g'] = max(r['g'], int(float(x['goals'] or 0)))
    r['a'] = max(r['a'], int(float(x['assists'] or 0)))
    r['min'] += float(x['minutes'] or 0)
    r['clubs'].append((x['league'], x['club'])); r['lg'].add(x['league'])
    r['avail'] = max(r['avail'], team_matches[(x['league'], x['season'])] * 90)
SCR, ASR = {}, {}
bg = collections.defaultdict(list)
for x in panel:
    if x['league'] in TOP5:
        bg[(x['league'], x['season'])].append((x['wyscout_id'], int(float(x['goals'] or 0)),
                                               int(float(x['assists'] or 0))))
for k, v in bg.items():
    for idx, key in ((1, 'g'), (2, 'a')):
        vals = sorted({t[idx] for t in v}, reverse=True)
        rank = {val: i + 1 for i, val in enumerate(vals)}
        for t in v:
            (SCR if key == 'g' else ASR)[(t[0], k[0], k[1])] = rank[t[idx]]

LY = collections.defaultdict(lambda: collections.defaultdict(set))
for w, yd in PY.items():
    for y, lgs in yd.items():
        for lg in lgs: LY[w][lg].add(y)
def useasons(w, U):
    ys = set()
    for lg in U:
        f = LY.get(w, {}).get(lg)
        if f: ys |= f
    return sorted(ys)

EV_KEYS = ['T5_TOTS', 'UCL_TOTS', 'T5_POTS', 'UCL_POTS', 'T5_SCORE_LEADER',
           'T5_ASSIST_LEADER', 'UCL_SCORE_LEADER', 'T5_SCORE_TOP5', 'T5_ASSIST_TOP5',
           'UCL_SCORE_TOP5', 'UCL_ASSIST_TOP2', 'BDOR_WINNER', 'BDOR_TOP5', 'BDOR_LIST',
           'YASHIN_WINNER', 'YASHIN_TOP3', 'YASHIN_LIST', 'FIFPRO_XI', 'GOLDEN_SHOE',
           'MV_TOP10_WORLD', 'MV_TOP3_POS', 'MV_TOP20_POS', 'GA30_T5', 'GA25_T5',
           'GA15_T5', 'CS_TOP2_80PCT_T5']
T5_ONLY = {'T5_TOTS', 'T5_POTS', 'T5_SCORE_LEADER', 'T5_ASSIST_LEADER', 'T5_SCORE_TOP5',
           'T5_ASSIST_TOP5', 'GA30_T5', 'GA25_T5', 'GA15_T5', 'CS_TOP2_80PCT_T5'}

def build_fact(w, ys, win):
    """g0_evidence_substrate.py's FACT record, with the window supplied rather than hard-coded."""
    pos = posof(w)
    t5y = [y for y in win if set(PY[w][y]) & TOP5]
    tags = {y: ekey(y) for y in win}
    e = E.get(w, {})
    ev = {}
    for k in EV_KEYS:
        got = set(e.get(k, ()))
        pool = t5y if k in T5_ONLY else win
        ev[k] = sorted(y for y in pool if tags[y] in got)
    ranks, pn, mvw = {}, {}, {}
    for y in win:
        m = mv.get(mvkey(y), {})
        r = m.get('pos', {}).get(w)
        if r:
            ranks[y] = r
            pn[y] = m.get('pos_n', {}).get(m.get('pos_of', {}).get(w, pos), 0)
        wr = m.get('world', {}).get(w)
        if wr: mvw[y] = wr
    gas = {y: T5F.get(w, {}).get(ekey(y), {}).get('ga', 0) for y in t5y}
    shares = {}
    for y in win:
        rec = T5F.get(w, {}).get(ekey(y))
        if rec and rec['avail']: shares[y] = min(rec['min'] / rec['avail'], 1.0)
    cs_seasons = []
    for y in t5y:
        rec = T5F.get(w, {}).get(ekey(y))
        if not rec or not rec['avail']: continue
        sh = rec['min'] / rec['avail']
        for lg, cl in rec['clubs']:
            t = TEAMCS.get((lg, ekey(y), cl))
            if t and t['cs_rank'].isdigit() and int(t['cs_rank']) <= 2 and sh >= MIN_SHARE_CS:
                cs_seasons.append(y); break
    sc_rank, as_rank = {}, {}
    for y in t5y:
        rec = T5F.get(w, {}).get(ekey(y))
        if not rec: continue
        bs = ba = None
        for lg in rec['lg']:
            r1 = SCR.get((w, lg, ekey(y))); r2 = ASR.get((w, lg, ekey(y)))
            if r1 and (bs is None or r1 < bs): bs = r1
            if r2 and (ba is None or r2 < ba): ba = r2
        if bs: sc_rank[y] = bs
        if ba: as_rank[y] = ba
    th = [max(FLOOR, round(0.005 * pn[y])) for y in pn if pn[y]]
    return {'pos': pos, 'win': win, 't5y': t5y, 'ev': ev, 'ranks': ranks, 'pos_n': pn,
            'mv_world': mvw, 'gas': gas, 'shares': shares, 'cs_seasons': cs_seasons,
            'sc_rank': sc_rank, 'as_rank': as_rank,
            'best_mv': min(ranks.values()) if ranks else None,
            'avg_mv': round(statistics.mean(ranks.values()), 1) if ranks else None,
            'scaled_thr': round(statistics.mean(th), 1) if th else None,
            'avg_ga': round(statistics.mean(gas.values()), 2) if gas else None,
            'n_ga15': sum(1 for v in gas.values() if v >= 15),
            'n_ga25': sum(1 for v in gas.values() if v >= 25),
            'n_ga30': sum(1 for v in gas.values() if v >= 30),
            'peak_ga': max(gas.values()) if gas else None,
            'avg_min': round(statistics.mean(shares.values()), 3) if shares else None,
            't': len(win), 'n_t5': len(t5y), 'all_seasons': ys}

# ---------------------------------------------------------------- the frozen Elite architecture
# VERIFY_Q1.py, reimplemented over a supplied window. classlib supplies the frozen Superstar rule and
# the six non-market direct criteria; MVOFF removes classlib's own market branch because the frozen
# architecture replaces it with MV_ELITE below.
MVOFF = dict(peak=0, scaled_frac=None)
TOP5S = TOP5
def row_of(w, y):
    c = []
    for lg in sorted(set(PY[w][y]) & TOP5S):
        r = NAT.get((w, ekey(y), lg))
        if r: c.append((-(r.get('minutes') or 0), lg, r))
    c.sort(key=lambda z: (z[0], z[1]))
    return c[0][2] if c else None
def pc(d, col, t=75):
    v = d['pct'].get(col)
    return v is not None and v >= t
def teamcs(d, t=75):
    return d['team_cs_pct'] is not None and d['team_cs_pct'] >= t
FORMS = {
    'GK': [lambda d: pc(d, 'Prevented goals per 90') and pc(d, 'clean_sheet_rate')],
    'DEF': [lambda d: teamcs(d) and (pc(d, 'Defensive duels won, %') or pc(d, 'PAdj Interceptions')
                                     or pc(d, 'Aerial duels won, %') or pc(d, 'Shots blocked per 90')),
            lambda d: pc(d, 'Assists per 90') and (pc(d, 'Key passes per 90') or pc(d, 'xA per 90')),
            lambda d: pc(d, 'Aerial duels won, %') and pc(d, 'Aerial duels per 90')],
    'MID': [lambda d: pc(d, 'Assists per 90') and (pc(d, 'Key passes per 90') or pc(d, 'xA per 90')),
            lambda d: pc(d, 'Progressive passes per 90') and pc(d, 'Accurate passes, %'),
            lambda d: pc(d, 'Defensive duels won, %') and pc(d, 'PAdj Interceptions')],
    'FWD': [lambda d: pc(d, 'Goals per 90') and (pc(d, 'Shots per 90') or pc(d, 'xG per 90')),
            lambda d: pc(d, 'Assists per 90') and (pc(d, 'Key passes per 90') or pc(d, 'xA per 90'))]}
def perf_concept(f, w):
    n = 0
    for y in f['t5y']:
        d = row_of(w, y)
        if d and any(fn(d) for fn in FORMS[f['pos']]): n += 1
    return n >= 2
def mean_min(f):
    return 0.0 if f['avg_min'] is None else f['avg_min']
def mkt(f, m):
    return f['best_mv'] is not None and f['best_mv'] <= m
def nteam(f, w, share):
    n = 0
    for y in f['t5y']:
        for r in SEAS.get((w, ekey(y)), [])[:1]:
            if r['share'] >= share and r['TOP30']: n += 1
    return n
def pos_pct_mean(f):
    pp = [100.0 * r / f['pos_n'][y] for y, r in f['ranks'].items() if f['pos_n'].get(y)]
    return statistics.mean(pp) if pp else None
EK6 = ('GA_ELITE', 'CS_ELITE', 'SCORE_TOP5_ANY', 'ASSIST_TOP_ANY', 'TOTS_ANY', 'BDOR_YASHIN_LIST')
def classify_frozen(w, f):
    c, d = classlib.classify(f, None, MVOFF)
    if c == 'Superstar':
        return 'Superstar', 'superstar'
    direct = [k for k in EK6 if k in set(d.get('E', []))]
    m = pos_pct_mean(f)
    if mkt(f, 28) or (m is not None and m <= 0.60): direct.append('MV_ELITE')
    est = []
    if f['n_t5'] >= 2 and mean_min(f) >= 0.40 and mkt(f, 70): est.append('A_market')
    if nteam(f, w, 0.50) >= 2 and (mkt(f, 100) or nteam(f, w, 0.70) >= 2):
        est.append('B_successful_club')
    perf = None
    if f['n_t5'] >= 2 and perf_concept(f, w) and mean_min(f) >= 0.60:
        sup = []
        if f['peak_ga'] and f['peak_ga'] >= 12: sup.append('GA12')
        if nteam(f, w, 0.50) >= 2: sup.append('top30_club_x2')
        if mean_min(f) >= 0.80: sup.append('mean_min_80')
        perf = sup or None
    route = '+'.join(direct + est + (['PERFORMANCE'] if perf else [])) or 'none'
    return ('Elite' if (direct or est or perf) else 'Regular'), route

# ---------------------------------------------------------------- the control: Version A re-run
rows = []
UNIV = {w: useasons(w, U8) for w in LY}
chk('players_with_any_eight_league_qualifying_season', sum(1 for v in UNIV.values() if v))
A_ids = [w for w, ys in UNIV.items() if len(ys) >= 6]
chk('VERSION_A_eligible_at_least_6_qualifying_seasons', len(A_ids), 2101)
cnt = collections.Counter()
for w in A_ids:
    ys = UNIV[w]
    win = ys[5:10]
    cl, route = classify_frozen(w, build_fact(w, ys, win))
    cnt[cl] += 1
    rows.append({'wy': str(w), 'version': 'A', 'depth': None, 'n_qual_seasons': len(ys),
                 'window_first': win[0], 'window_last': win[-1], 'window_len': len(win),
                 'final_class': cl, 'route': route, 'pos_career': posof(w)})
P("  Version A re-run under this code: %s" % dict(cnt))
chk('version_A_Superstar', cnt['Superstar'], 74)
chk('version_A_Elite', cnt['Elite'], 374)
chk('version_A_Regular', cnt['Regular'], 1653)
# agreement with the frozen label file, player by player
FZ = pd.read_csv(os.path.join(DATA, 'verify_q1_player_level.csv'), encoding='utf-8-sig')
FZ['wy'] = FZ.wyscout_id.astype('Int64').astype(str)
mine = {r['wy']: r['final_class'] for r in rows if r['version'] == 'A'}
agree = sum(1 for w, c in zip(FZ.wy, FZ.final_class) if mine.get(w) == c)
chk('players_agreeing_with_the_frozen_label_file', agree, 2101)

# ---------------------------------------------------------------- Version B at the four depths
EXP = {1: (3755, 120, 814, 2821), 2: (2826, 118, 672, 2036),
       3: (2101, 103, 533, 1465), 5: (1031, 69, 286, 676)}
for H in (1, 2, 3, 5):
    ids = [w for w, ys in UNIV.items() if len(ys) >= H + 3]
    c = collections.Counter()
    for w in ids:
        ys = UNIV[w]
        win = ys[H:H + 5]
        cl, route = classify_frozen(w, build_fact(w, ys, win))
        c[cl] += 1
        rows.append({'wy': str(w), 'version': 'B', 'depth': H, 'n_qual_seasons': len(ys),
                     'window_first': win[0], 'window_last': win[-1], 'window_len': len(win),
                     'final_class': cl, 'route': route, 'pos_career': posof(w)})
    n, s, e, r = EXP[H]
    chk('VERSION_B_RS1_%d_eligible' % H, len(ids), n)
    chk('version_B_RS1_%d_Superstar' % H, c['Superstar'], s)
    chk('version_B_RS1_%d_Elite' % H, c['Elite'], e)
    chk('version_B_RS1_%d_Regular' % H, c['Regular'], r)

R = pd.DataFrame(rows)
# positional distribution of Version B at RS1, for section 5.3's check
b1 = R[(R.version == 'B') & (R.depth == 1)]
pc = b1.pos_career.value_counts().to_dict()
P("  Version B RS1 positional distribution: %s" % pc)
for p, e in (('GK', 255), ('DEF', 1455), ('MID', 1161), ('FWD', 884)):
    chk('version_B_RS1_pos_%s' % p, int(pc.get(p, 0)), e)

X = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'), columns=['wy', 'pid'])
R = R.merge(X.drop_duplicates(), on='wy', how='left')
chk('label_rows_without_a_canonical_player_key', int(R.pid.isna().sum()))
f = os.path.join(CORE, 's08_classB_labels.parquet')
R.to_parquet(f, index=False, compression='zstd')
P("saved s08_classB_labels.parquet  %.1f MB  %s x %d"
  % (os.path.getsize(f) / 1e6, F(len(R)), R.shape[1]))
LOG['output'] = {'rows': int(len(R)), 'cols': int(R.shape[1]),
                 'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()}
json.dump(LOG, open(os.path.join(LOGS, 's08_classification_b.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("\nchecks: %d MATCH, %d DIFF" % (len(LOG['checks']) - len(bad), len(bad)))
for c in bad: P("  DIFF %-38s observed %-8s published %s" % (c['check'], c['observed'], c['expected']))
