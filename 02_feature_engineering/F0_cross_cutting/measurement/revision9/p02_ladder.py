# -*- coding: utf-8 -*-
"""Cumulative ladder from the feature-engineering panel's rules to the Index's rules.
Each step adds exactly one Index rule and reports what it costs."""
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
COLS = ['Wyscout id', 'tm_id', 'Team within selected timeframe', 'Team',
        'Primary position', 'Position', 'Minutes played', 'Matches played']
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
    d = pd.read_csv(f, usecols=lambda c: c in COLS, encoding='utf-8-sig', low_memory=False)
    for c in COLS:
        if c not in d.columns: d[c] = np.nan
    d = d[COLS]; d['comp'] = comp; d['season'] = y1
    rows.append(d)
X0 = pd.concat(rows, ignore_index=True)
X0 = X0[X0.season <= 2025].copy()
X0['Minutes played'] = pd.to_numeric(X0['Minutes played'], errors='coerce')
X0['Matches played'] = pd.to_numeric(X0['Matches played'], errors='coerce')
X0['wy'] = X0['Wyscout id'].astype('Int64').astype(str)
X0['club'] = X0['Team within selected timeframe'].fillna(X0['Team'])

tm = X0.loc[X0.tm_id.notna(), ['wy', 'tm_id']].drop_duplicates()
TM = dict(zip(tm.wy, tm.tm_id.astype('Int64').astype(str)))
EX = pd.read_csv(os.path.join(HO, 'identity_exceptions.csv'), encoding='utf-8-sig')
EX['wy'] = EX.wyscout_id.astype('Int64').astype(str)
RM = dict(zip(EX.loc[EX.status == 'REMAP', 'wy'],
              EX.loc[EX.status == 'REMAP', 'production_player_id'].astype(str)))
EXCL = set(EX.loc[EX.status == 'EXCLUDE', 'wy'])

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


def run(label, identity, exceptions, dedup, carry):
    X = X0
    if exceptions:
        X = X[~X.wy.isin(EXCL)]
    if identity:
        key = np.where(X.wy.isin(TM), ['TM' + TM.get(w, '') for w in X.wy],
                       ['WY' + w for w in X.wy])
        key = pd.Series(key, index=X.index)
        if exceptions:
            key = pd.Series(np.where(X.wy.isin(RM), X.wy.map(RM), key), index=X.index)
    else:
        key = X.wy
    X = X.assign(pid=key)
    if dedup:
        X = (X.sort_values(['Minutes played', 'Matches played'], ascending=False)
               .drop_duplicates(['pid', 'season', 'comp', 'club'], keep='first'))
    X = X.assign(mn=X['Minutes played'].fillna(0.0))
    g = X.groupby(['pid', 'season'], sort=False)
    A = pd.DataFrame({'minutes': g['mn'].sum()}).reset_index()
    npsall = len(A)
    E = A[A.minutes >= 450].copy()
    top = X.sort_values('mn').groupby(['pid', 'season']).tail(1).set_index(['pid', 'season'])
    E = E.set_index(['pid', 'season'])
    E['pos'] = top['Primary position'].map(coarse)
    if carry:
        E['pos'] = E['pos'].fillna(top['Position'].map(coarse))
        E = E.reset_index()
        res = E[E.pos.notna()].sort_values('season').groupby('pid').pos.last()
        E['pos'] = E.pos.fillna(E.pid.map(res))
    else:
        E = E.reset_index()
    S = E[E.pos.notna()]
    P("%-46s consolidated %s | screened %s | eligible %s | players %s"
      % (label, F(npsall), F(len(E)), F(len(S)), F(S.pid.nunique())))
    return npsall, len(E), len(S), S.pid.nunique()


P("rule set                                       "
  "consolidated | >=450 | with position | players")
P("-" * 120)
r0 = run("0  feature-engineering panel (Wyscout id)", False, False, False, False)
r1 = run("1  + duplicate-spell rule", False, False, True, False)
r2 = run("2  + identity rule (tm_id merge)", True, False, True, False)
r3 = run("3  + identity exceptions", True, True, True, False)
r4 = run("4  + career-carry position resolution", True, True, True, True)
P("-" * 120)
P("TOTAL  player-seasons %+d   players %+d" % (r4[2] - r0[2], r4[3] - r0[3]))
for a, b, n in ((r0, r1, '1 duplicate-spell rule'), (r1, r2, '2 identity rule'),
                (r2, r3, '3 identity exceptions'), (r3, r4, '4 career-carry')):
    P("   step %-26s  eligible %+6d   players %+6d" % (n, b[2] - a[2], b[3] - a[3]))
