# -*- coding: utf-8 -*-
"""Reconciliation probe 2: the ladder read as destination-anchored.
Section 3.3's second step is "both leagues in the common scope", which only reduces anything if the
starting population already admits an out-of-scope SOURCE. Diagnostic only."""
import os, sys
import pandas as pd, numpy as np
ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(*a): print(*a); sys.stdout.flush()
f = lambda n: format(int(n), ',')
Y = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'), encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(STG, 'data', '_core', 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'minutes', 'in_scope', 'comp'])

def pairs(df):
    df = df.sort_values(['pid', 'season', 'club'])
    k = df.groupby('pid').cumcount()
    a = df.assign(k=k); b = a.copy(); b['k'] = b.k - 1
    p = a.merge(b, on=['pid', 'k'], suffixes=('_s', '_d'))
    p = p[p.club_s != p.club_d].copy(); p['gap'] = p.season_d - p.season_s
    return p

for lab, base in (('ALL', C), ('SENIOR', C[~C.comp.isin(Y)])):
    for smin in (0, 450):
        p = pairs(base)
        q = p[(p.minutes_d >= 900) & (p.in_scope_d.astype(bool)) & (p.minutes_s >= smin)]
        s = q[q.in_scope_s.astype(bool)]
        g = s[s.gap <= 1]
        P("%-7s src>=%3dmin | starting(dest in scope,>=900) %9s (pl %8s) | + src in scope %9s (pl %8s)"
          " | gap<=1 %9s (pl %8s)"
          % (lab, smin, f(len(q)), f(q.pid.nunique()), f(len(s)), f(s.pid.nunique()),
             f(len(g)), f(g.pid.nunique())))
        P("        gap dist of starting: %s" % q.gap.clip(upper=5).value_counts().sort_index().to_dict())
        P("        gap dist after scope: %s" % s.gap.clip(upper=5).value_counts().sort_index().to_dict())
P("[published: starting 138,082 / 65,329 | in scope 113,744 / 52,793 | gap<=1 105,855 / 49,468]")
P("[published gap dist (corroboration table): 0->15,825 1->110,448 2->8,030 3->2,143 4->911 5+->725]")
