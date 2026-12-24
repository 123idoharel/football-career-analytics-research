# -*- coding: utf-8 -*-
"""STAGE 1 / s06 - the club-season history, across EVERY Combined Data export.

A transition is read off the player's own ordered club history. That history must be built on all
observed competitions, not only the 131 in scope: if it were built on the scope alone, a move through
a club the scope does not cover would be silently reconnected into a direct transfer that never
happened. Section 3.3's ladder confirms the order - the starting population is built first and the
scope filter is applied afterwards.

Grain: one row per (player, season, club), aggregating that club-season's competitions.
Output: data/_core/s06_club_seasons.parquet
READ-ONLY on every source.
"""
import os, re, sys, glob, json, hashlib, datetime
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD   = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's06_club_history.py', 'run_utc': datetime.datetime.utcnow().isoformat(), 'checks': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-38s %12s %s" % (n, F(g), '' if e is None else '[expect %s]%s'
                           % (F(e), '' if g == e else '  <-- DIFF')))

LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition); TIER = dict(zip(LG.competition, LG.tier))
SW = pd.read_csv(os.path.join(HO, 'season_windows.csv'), encoding='utf-8-sig')
WIN = {r.file: (r.season_start, r.season_end) for r in SW.itertuples()}

COLS = ['Wyscout id', 'tm_id', 'Team', 'Team within selected timeframe', 'Competition',
        'Minutes played', 'Matches played', 'Primary position', 'Position', 'Age']
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
rows = []
for f in sorted(glob.glob(os.path.join(CD, '*.csv'))):
    stem = os.path.splitext(os.path.basename(f))[0]
    m = pat2.match(stem); fmt = 'european'
    if m: comp, y1 = m.group(1), 2000 + int(m.group(2))
    else:
        m = pat1.match(stem); fmt = 'calendar'
        if not m: continue
        comp, y1 = m.group(1), int(m.group(2))
    if y1 > 2025: continue
    d = pd.read_csv(f, usecols=lambda c: c in COLS, encoding='utf-8-sig', low_memory=False)
    for c in COLS:
        if c not in d.columns: d[c] = np.nan
    d = d[COLS]; d['comp'] = comp; d['season'] = np.int16(y1); d['fmt'] = fmt
    d['src_file'] = os.path.basename(f); d['in_scope'] = comp in SCOPE
    rows.append(d)
X = pd.concat(rows, ignore_index=True); del rows
chk('source_rows_all_competitions', len(X))

for c in ['Minutes played', 'Matches played', 'Age']:
    X[c] = pd.to_numeric(X[c], errors='coerce').astype('float32')
X['wy'] = X['Wyscout id'].astype('Int64').astype(str)
tm = X.loc[X.tm_id.notna(), ['wy', 'tm_id']].drop_duplicates()
TM = dict(zip(tm.wy, tm.tm_id.astype('Int64').astype(str)))
EX = pd.read_csv(os.path.join(HO, 'identity_exceptions.csv'), encoding='utf-8-sig')
EX['wy'] = EX.wyscout_id.astype('Int64').astype(str)
RM = dict(zip(EX.loc[EX.status == 'REMAP', 'wy'], EX.loc[EX.status == 'REMAP', 'production_player_id'].astype(str)))
EXCL = set(EX.loc[EX.status == 'EXCLUDE', 'wy'])
X = X[~X.wy.isin(EXCL)].copy()
X['pid'] = ['TM' + TM[w] if w in TM else 'WY' + w for w in X.wy]
X['pid'] = np.where(X.wy.isin(RM), X.wy.map(RM), X.pid)
X['club'] = X['Team within selected timeframe'].fillna(X['Team'])
chk('rows_without_any_club_name', int(X.club.isna().sum()))
X = X[X.club.notna()].copy()
X['mn'] = X['Minutes played'].fillna(0.0)
X['tier'] = X['comp'].map(TIER).astype('float32')
w = [WIN.get(f, (None, None)) for f in X.src_file]
X['season_start'] = [t[0] for t in w]; X['season_end'] = [t[1] for t in w]

# the approved duplicate-spell rule, then the club-season grain
n0 = len(X)
X = (X.sort_values(['Minutes played', 'Matches played'], ascending=False)
       .drop_duplicates(['pid', 'season', 'comp', 'club'], keep='first'))
chk('duplicate_spells_dropped', n0 - len(X))
chk('spells_all_competitions', len(X))

g = X.groupby(['pid', 'season', 'club'], sort=False)
C = pd.DataFrame({'minutes': g['mn'].sum(), 'matches': g['Matches played'].sum(min_count=1),
                  'n_comps': g['comp'].nunique(),
                  'any_in_scope': g['in_scope'].max(), 'tier_best': g['tier'].min()})
top = X.sort_values('mn').groupby(['pid', 'season', 'club']).tail(1).set_index(['pid', 'season', 'club'])
for c in ['comp', 'tier', 'in_scope', 'fmt', 'season_start', 'season_end', 'src_file',
          'Primary position', 'Age', 'wy']:
    C[c] = top[c]
C = C.rename(columns={'Primary position': 'pos_primary', 'Age': 'age'}).reset_index()
chk('CLUB_SEASONS_all_competitions', len(C))
chk('club_seasons_in_scope', int(C.in_scope.sum()))
chk('players', C.pid.nunique())
chk('club_seasons_with_900_or_more_minutes', int((C.minutes >= 900).sum()))
mc = C.groupby(['pid', 'season']).size()
chk('player_seasons_with_more_than_one_club', int((mc > 1).sum()))
chk('player_seasons_with_three_or_more_clubs', int((mc > 2).sum()))

f = os.path.join(CORE, 's06_club_seasons.parquet')
C.to_parquet(f, index=False, compression='zstd')
P("saved s06_club_seasons.parquet  %.1f MB  %s x %d" % (os.path.getsize(f) / 1e6, F(len(C)), C.shape[1]))
LOG['output'] = {'rows': int(len(C)), 'cols': int(C.shape[1]),
                 'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()}
json.dump(LOG, open(os.path.join(LOGS, 's06_club_history.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
