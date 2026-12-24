# -*- coding: utf-8 -*-
"""Rebuild the metric panel on the SHARED professional population: Index identity
rules (pid + exceptions), duplicate-spell rule, competition filtering before
aggregation, frozen Part-A consolidation, career-carry position resolution.
Target: 427,558 eligible player-seasons / 111,935 players."""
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
TIER = dict(zip(LG.competition, LG.tier))

ID = ['Wyscout id', 'tm_id', 'Team within selected timeframe', 'Team',
      'Primary position', 'Position', 'Minutes played', 'Matches played', 'Age', 'Height']
hdr = pd.read_csv(os.path.join(CD, '1. HNL 24-25.csv'), nrows=0, encoding='utf-8-sig')
ALLCOLS = list(hdr.columns)
PERF = ALLCOLS[19:25] + ALLCOLS[31:125]
P("performance columns in export: %d" % len(PERF))

pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
rows = []
for f in sorted(glob.glob(os.path.join(CD, '*.csv'))):
    stem = os.path.splitext(os.path.basename(f))[0]
    m = pat2.match(stem)
    if m: comp, y1 = m.group(1), 2000 + int(m.group(2))
    else:
        m = pat1.match(stem)
        if not m: continue
        comp, y1 = m.group(1), int(m.group(2))
    if comp not in SCOPE: continue
    d = pd.read_csv(f, usecols=lambda c: c in ID or c in PERF, encoding='utf-8-sig',
                    low_memory=False)
    for c in ID + PERF:
        if c not in d.columns: d[c] = np.nan
    d = d[ID + PERF]; d['comp'] = comp; d['season'] = y1
    rows.append(d)
X = pd.concat(rows, ignore_index=True)
del rows
X = X[X.season <= 2025].copy()
P("in-scope source rows: %s" % F(len(X)))

for c in PERF + ['Minutes played', 'Matches played', 'Age', 'Height']:
    X[c] = pd.to_numeric(X[c], errors='coerce').astype('float32')
X['wy'] = X['Wyscout id'].astype('Int64').astype(str)
X['club'] = X['Team within selected timeframe'].fillna(X['Team'])

# ---- identity --------------------------------------------------------------
tm = X.loc[X.tm_id.notna(), ['wy', 'tm_id']].drop_duplicates()
TM = dict(zip(tm.wy, tm.tm_id.astype('Int64').astype(str)))
EX = pd.read_csv(os.path.join(HO, 'identity_exceptions.csv'), encoding='utf-8-sig')
EX['wy'] = EX.wyscout_id.astype('Int64').astype(str)
RM = dict(zip(EX.loc[EX.status == 'REMAP', 'wy'],
              EX.loc[EX.status == 'REMAP', 'production_player_id'].astype(str)))
EXCL = set(EX.loc[EX.status == 'EXCLUDE', 'wy'])
X = X[~X.wy.isin(EXCL)].copy()
X['pid'] = ['TM' + TM[w] if w in TM else 'WY' + w for w in X.wy]
X['pid'] = np.where(X.wy.isin(RM), X.wy.map(RM), X.pid)
P("players: %s" % F(X.pid.nunique()))

# ---- duplicate-spell rule --------------------------------------------------
n0 = len(X)
X = (X.sort_values(['Minutes played', 'Matches played'], ascending=False)
       .drop_duplicates(['pid', 'season', 'comp', 'club'], keep='first'))
P("duplicate spells dropped: %s   spells: %s" % (F(n0 - len(X)), F(len(X))))

# ---- the duplicate export column -------------------------------------------
a, b = X['Aerial duels per 90'], X['Aerial duels per 90.1']
m = a.notna() & b.notna()
P("Aerial duels per 90 vs .1: both present %s, identical %s, max |diff| %s"
  % (F(m.sum()), F((a[m] == b[m]).sum()), float((a[m] - b[m]).abs().max())))
X = X.drop(columns=['Aerial duels per 90.1'])
PERF = [c for c in PERF if c != 'Aerial duels per 90.1']

ACC = ['Goals', 'Assists', 'xG', 'xA', 'Non-penalty goals', 'Head goals', 'Shots',
       'Yellow cards', 'Red cards', 'Conceded goals', 'Shots against', 'Clean sheets',
       'xG against', 'Prevented goals', 'Penalties taken']
PCT = [c for c in PERF if c.endswith(', %')]
AVG = ['Average pass length, m', 'Average long pass length, m']
PER90 = [c for c in PERF if c not in ACC and c not in PCT and c not in AVG]
SPECIAL = {'Goal conversion, %': 'Shots per 90', 'Shots on target, %': 'Shots per 90',
           'Save rate, %': 'Shots against per 90', 'Penalty conversion, %': 'Penalties taken',
           'Direct free kicks on target, %': 'Direct free kicks per 90'}
def partner(c):
    if c in SPECIAL: return SPECIAL[c]
    b = c[:-3]
    for p in ('Accurate ', 'Successful '):
        if b.startswith(p): b = b[len(p):]
    if b.endswith(' won'): b = b[:-4]
    return b[0].upper() + b[1:] + ' per 90'
PMAP = {c: partner(c) for c in PCT}
P("families: ACC %d PCT %d AVG %d PER90 %d  unpaired %s"
  % (len(ACC), len(PCT), len(AVG), len(PER90),
     [c for c, p in PMAP.items() if p not in X.columns]))

# ---- consolidate to (pid, season) ------------------------------------------
X['mn'] = X['Minutes played'].fillna(0.0)
K = [X['pid'], X['season']]
g = X.groupby(['pid', 'season'], sort=False)
out = {'minutes': g['mn'].sum(), 'matches': g['Matches played'].sum(min_count=1),
       'nrows': g.size()}
for c in ACC:
    out[c] = g[c].sum(min_count=1)
for c in PER90:
    num = (X[c].fillna(0.0) * X['mn']).groupby(K).sum()
    den = (X[c].notna() * X['mn']).groupby(K).sum()
    out[c] = num / den.replace(0, np.nan)
for c in AVG:
    vol = (X['Long passes per 90'] if 'long' in c else X['Passes per 90']) * X['mn'] / 90.0
    num = (X[c].fillna(0.0) * vol.fillna(0.0)).groupby(K).sum()
    den = (X[c].notna() * vol).groupby(K).sum()
    out[c] = num / den.replace(0, np.nan)
# percentage denominators, kept so availability can be decomposed later
DENOM = {}
for c in PCT:
    p = PMAP[c]
    den_row = X[p] if p in ACC else X[p] * X['mn'] / 90.0
    den_row = den_row.where(X[c].notna())
    num_row = X[c] / 100.0 * den_row
    dn = den_row.groupby(K).sum(min_count=1)
    nm = num_row.groupby(K).sum(min_count=1)
    out[c] = 100.0 * nm / dn.replace(0, np.nan)
    DENOM['__den__' + c] = dn
out.update(DENOM)
# source-column presence: did ANY source row of this player-season carry a value?
for c in PERF:
    out['__src__' + c] = X[c].notna().groupby(K).max()

S = pd.DataFrame(out)
S['clean_sheet_rate'] = S['Clean sheets'] / S['matches'].replace(0, np.nan)
S['__src__clean_sheet_rate'] = S['__src__Clean sheets'] & (S['matches'] > 0)

idx = X.sort_values('mn').groupby(['pid', 'season']).tail(1).set_index(['pid', 'season'])
S['pos_raw'] = idx['Primary position']
S['pos_list'] = idx['Position']
S['comp'] = idx['comp']; S['age'] = idx['Age']; S['height'] = idx['Height']
S = S.reset_index()
P("consolidated player-seasons: %s" % F(len(S)))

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

E = S[S.minutes >= 450].copy()
P("screened (>=450): %s   players %s" % (F(len(E)), F(E.pid.nunique())))
E['pos'] = E['pos_raw'].map(coarse)
E['pos'] = E['pos'].fillna(E['pos_list'].map(coarse))
res = E[E.pos.notna()].sort_values('season').groupby('pid').pos.last()
E['pos'] = E.pos.fillna(E.pid.map(res))
E = E[E.pos.notna()].copy()
E['tier'] = E['comp'].map(TIER)
P("ELIGIBLE: %s   players %s   tier coverage %.4f"
  % (F(len(E)), F(E.pid.nunique()), E.tier.notna().mean()))
P(E.pos.value_counts().to_string())
E.to_parquet(os.path.join(SCR, 'p03_panel.parquet'), index=False)
P("saved -> p03_panel.parquet  %.1f MB"
  % (os.path.getsize(os.path.join(SCR, 'p03_panel.parquet')) / 1e6))
