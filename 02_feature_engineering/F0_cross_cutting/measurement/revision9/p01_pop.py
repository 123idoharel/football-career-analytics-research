# -*- coding: utf-8 -*-
"""Rebuild the shared professional population under the Index's DATA_CONSTRUCTION
rules exactly, and locate every step at which the feature-engineering panel
(m03_panel.parquet, keyed on raw Wyscout id) diverges from it.
READ-ONLY on the project."""
import os, re, sys, glob
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO = os.path.join(ROOT, 'research', 'academic_research', 'full_research', 'professional_level',
                  'HANDOVER_SAGI', 'reference')
SCR = os.path.dirname(os.path.abspath(__file__))
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')

LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition)
P("scope competitions: %d" % len(SCOPE))

COLS = ['Wyscout id', 'tm_id', 'Team within selected timeframe', 'Team',
        'Primary position', 'Position', 'Minutes played', 'Matches played']

files = sorted(glob.glob(os.path.join(CD, '*.csv')))
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$')
pat1 = re.compile(r'^(.*) (\d{4})$')
rows, kept = [], 0
for f in files:
    stem = os.path.splitext(os.path.basename(f))[0]
    m = pat2.match(stem)
    if m:
        comp, y1 = m.group(1), 2000 + int(m.group(2))
    else:
        m = pat1.match(stem)
        if not m: continue
        comp, y1 = m.group(1), int(m.group(2))
    if comp not in SCOPE: continue
    d = pd.read_csv(f, usecols=lambda c: c in COLS, encoding='utf-8-sig', low_memory=False)
    for c in COLS:
        if c not in d.columns: d[c] = np.nan
    d = d[COLS]
    d['comp'] = comp; d['season'] = y1
    rows.append(d); kept += 1
P("files kept: %d" % kept)

X = pd.concat(rows, ignore_index=True)
P("all source rows (incl. 2026): %s" % F(len(X)))
X = X[X.season <= 2025].copy()
P("in-scope source rows 2015-2025: %s   [gate expects 632,231]" % F(len(X)))

X['Minutes played'] = pd.to_numeric(X['Minutes played'], errors='coerce')
X['Matches played'] = pd.to_numeric(X['Matches played'], errors='coerce')
X['wy'] = X['Wyscout id'].astype('Int64').astype(str)
P("distinct Wyscout ids: %s   [gate expects 163,531]" % F(X.wy.nunique()))

# ---- 4.2 standard identity rule -------------------------------------------
tm = X.loc[X.tm_id.notna(), ['wy', 'tm_id']].drop_duplicates()
P("Wyscout ids carrying two different tm_id: %d"
  % int((tm.groupby('wy').tm_id.nunique() > 1).sum()))
TM = dict(zip(tm.wy, tm.tm_id.astype('Int64').astype(str)))
X['pid'] = X.wy.map(lambda w: 'TM' + TM[w] if w in TM else 'WY' + w)
P("distinct pid, rule only: %s" % F(X.pid.nunique()))

# ---- 4.3/4.4 exceptions ----------------------------------------------------
EX = pd.read_csv(os.path.join(HO, 'identity_exceptions.csv'), encoding='utf-8-sig')
EX['wy'] = EX.wyscout_id.astype('Int64').astype(str)
P("exceptions: REMAP %d  EXCLUDE %d"
  % (int((EX.status == 'REMAP').sum()), int((EX.status == 'EXCLUDE').sum())))
RM = dict(zip(EX.loc[EX.status == 'REMAP', 'wy'],
              EX.loc[EX.status == 'REMAP', 'production_player_id'].astype(str)))
EXCL = set(EX.loc[EX.status == 'EXCLUDE', 'wy'])
X['pid'] = np.where(X.wy.isin(RM), X.wy.map(RM), X.pid)
nex = int(X.wy.isin(EXCL).sum())
P("rows dropped by EXCLUDE: %s  (minutes %s)"
  % (F(nex), F(X.loc[X.wy.isin(EXCL), 'Minutes played'].fillna(0).sum())))
X = X[~X.wy.isin(EXCL)].copy()
P("distinct players after rule + exceptions: %s   [gate expects 162,095]" % F(X.pid.nunique()))

# ---- 5 spell construction --------------------------------------------------
X['club'] = X['Team within selected timeframe']
nfall = int(X.club.isna().sum())
X['club'] = X.club.fillna(X['Team'])
P("club fallback to 'Team': %d rows   [gate expects 93]" % nfall)
before = len(X)
SP = (X.sort_values(['Minutes played', 'Matches played'], ascending=False)
        .drop_duplicates(['pid', 'season', 'comp', 'club'], keep='first'))
P("duplicate spells dropped: %s   [gate expects 2,012]" % F(before - len(SP)))
P("spells: %s   [gate expects 629,633]" % F(len(SP)))

# ---- 6 aggregation to (pid, season) ---------------------------------------
SP = SP.copy()
SP['mn'] = SP['Minutes played'].fillna(0.0)
g = SP.groupby(['pid', 'season'], sort=False)
A = pd.DataFrame({'minutes': g['mn'].sum(), 'nspell': g.size()}).reset_index()
P("player-seasons with any in-scope minutes: %s   [gate expects 589,542]" % F(len(A)))

E = A[A.minutes >= 450].copy()
P("SCREENED player-seasons (>=450): %s   [gate expects 427,782]" % F(len(E)))
P("SCREENED players: %s   [gate expects 112,159]" % F(E.pid.nunique()))

# ---- 7 position resolution with career carry -------------------------------
DEFS = set('CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB'.split())
MIDS = set('DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3 RMF LMF AMF LAMF RAMF'.split())
FWDS = set('LW RW LWF RWF CF SS'.split())
def coarse(p):
    if p is None or (isinstance(p, float) and np.isnan(p)): return None
    t = str(p).split(',')[0].strip()
    if t == 'GK': return 'GK'
    if t in DEFS: return 'DEF'
    if t in MIDS: return 'MID'
    if t in FWDS: return 'FWD'
    return None

# the player-season's position: from its highest-minutes spell
top = SP.sort_values('mn').groupby(['pid', 'season']).tail(1)
top = top.set_index(['pid', 'season'])
E = E.set_index(['pid', 'season'])
E['p1'] = top['Primary position']
E['plist'] = top['Position']
E['pos'] = E['p1'].map(coarse)
u1 = int(E.pos.isna().sum())
E['pos'] = E['pos'].fillna(E['plist'].map(coarse))
u2 = int(E.pos.isna().sum())
E = E.reset_index()
# career carry: the player's own latest resolved group
res = E[E.pos.notna()].sort_values('season').groupby('pid').pos.last()
E['pos'] = E.pos.fillna(E.pid.map(res))
u3 = int(E.pos.isna().sum())
P("unresolved: Primary position %d -> Position list %d -> career-carry %d   [gate 587/587/224]"
  % (u1, u2, u3))

S = E[E.pos.notna()]
P("SCOREABLE player-seasons: %s   [gate expects 427,558]" % F(len(S)))
P("SCOREABLE players: %s   [gate expects 111,935]" % F(S.pid.nunique()))
P("\nby position:\n%s" % S.pos.value_counts().to_string())
P("\nby season:\n%s" % S.groupby('season').size().to_string())

S.to_parquet(os.path.join(SCR, 'p01_scoreable.parquet'), index=False)
X[['wy', 'pid']].drop_duplicates().to_parquet(os.path.join(SCR, 'p01_pidmap.parquet'), index=False)
P("\nsaved p01_scoreable.parquet and p01_pidmap.parquet")
