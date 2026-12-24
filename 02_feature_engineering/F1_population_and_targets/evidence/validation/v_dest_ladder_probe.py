# -*- coding: utf-8 -*-
"""Reconciliation probe: which arrival construction reproduces section 3.3's ladder
(138,082 starting -> 113,744 both in scope -> 105,855 gap<=1 / 49,468 players)?
Diagnostic only - writes nothing but its own stdout."""
import os, sys
import pandas as pd, numpy as np
ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(*a): print(*a); sys.stdout.flush()
f = lambda n: format(int(n), ',')

Y = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'),
                    encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(STG, 'data', '_core', 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'minutes', 'in_scope', 'comp'])
P("club-seasons %s   youth %s   player-seasons %s"
  % (f(len(C)), f(C.comp.isin(Y).sum()), f(C.groupby(['pid', 'season']).ngroups)))
S = C[~C.comp.isin(Y)].copy()
P("senior club-seasons %s   senior player-seasons %s  [section 3.4 cites 758,622]"
  % (f(len(S)), f(S.groupby(['pid', 'season']).ngroups)))
mc = S.groupby(['pid', 'season']).size()
P("senior multi-club player-seasons %s (%.2f%%)  [section 3.4 cites 52,148 / 6.87%%]"
  % (f((mc > 1).sum()), 100 * (mc > 1).mean()))

def pairs(df):
    df = df.sort_values(['pid', 'season', 'club'])
    k = df.groupby('pid').cumcount()
    a = df.assign(k=k); b = a.copy(); b['k'] = b.k - 1
    p = a.merge(b, on=['pid', 'k'], suffixes=('_s', '_d'))
    p = p[p.club_s != p.club_d].copy(); p['gap'] = p.season_d - p.season_s
    return p

for lab, base in (('ALL competitions', C), ('SENIOR only', S)):
    for mind in (0, 900):
        p = pairs(base)
        q = p[p.minutes_d >= mind] if mind else p
        s = q[q.in_scope_s.astype(bool) & q.in_scope_d.astype(bool)]
        g = s[s.gap <= 1]
        P("\n%-18s dest>=%4d  starting %9s (pl %8s) | in scope %9s (pl %8s) | gap<=1 %9s (pl %8s)"
          % (lab, mind, f(len(q)), f(q.pid.nunique()), f(len(s)), f(s.pid.nunique()),
             f(len(g)), f(g.pid.nunique())))
        P("                   gap distribution of the starting population: %s"
          % q.gap.clip(upper=5).value_counts().sort_index().to_dict())
P("\n[section 3.2 gap distribution: 0->15,825  1->110,448  2->8,030  3->2,143  4->911  5+->725"
  "  = 138,082]")
