# -*- coding: utf-8 -*-
"""Destination side: (a) why the published depth row differs from the depth the
representation actually uses, (b) do the 36 destination targets behave differently for
depth-1 arrivals, approximated at the player-season grain. Descriptive only."""
import os, sys, pickle
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
ROOT = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
def P(*a): print(*a); sys.stdout.flush()
pd.set_option('display.width', 260); pd.set_option('display.max_rows', 300)
f = lambda n: format(int(n), ',')

TARGETS = {
 'GK': ['Conceded goals per 90', 'Shots against per 90', 'Exits per 90',
        'Accurate passes, %', 'Passes per 90', 'Forward passes per 90'],
 'DEF': ['Accurate passes, %', 'Progressive passes per 90', 'Passes per 90',
         'Forward passes per 90', 'Defensive duels per 90', 'Defensive duels won, %',
         'Aerial duels per 90', 'Aerial duels won, %', 'Interceptions per 90',
         'Sliding tackles per 90'],
 'MID': ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
         'Key passes per 90', 'Smart passes per 90', 'Progressive runs per 90',
         'Defensive duels per 90', 'Defensive duels won, %', 'Interceptions per 90',
         'Duels won, %'],
 'ATT': ['xG per 90', 'Goals per 90', 'Shots per 90', 'Touches in box per 90',
         'xA per 90', 'Key passes per 90', 'Dribbles per 90', 'Progressive runs per 90',
         'Offensive duels per 90', 'Offensive duels won, %'],
}
NAMES = sorted({m for v in TARGETS.values() for m in v})

S = pd.read_parquet(os.path.join(SCR, 'p01_scoreable.parquet')).sort_values(['pid', 'season'])
S['rank'] = S.groupby('pid').cumcount() + 1
S['depth'] = S['rank'].clip(upper=5)
DEPTH = S.set_index(['pid', 'season'])[['depth']]
SCOPE = pickle.load(open(os.path.join(SCR, 'x02_mv.pkl'), 'rb'))['scope']

D = pd.read_parquet(os.path.join(SCR, 'w05_dest_final.parquet'))
D['pid'] = D.pid.astype(str)
D = D[D.src_comp.isin(SCOPE) & D.dest_comp.isin(SCOPE)].copy()
D = D.rename(columns={'depth': 'depth_asbuilt'}).join(DEPTH, on=['pid', 'src_season'])
D = D[D.depth.notna()].copy(); D['depth'] = D.depth.astype(int)

# -------------------------------------------------- (a) the two depth definitions
P("=" * 112)
P("WHY THE PUBLISHED DEPTH ROW DIFFERS FROM THE DEPTH THE REPRESENTATION USES")
P("=" * 112)
ab = D.depth_asbuilt.clip(upper=5)
P("  published (any season with minutes>0, any league): %s"
  % ab.value_counts().sort_index().to_dict())
P("  qualifying seasons only (>=450 min, 131 leagues) : %s"
  % D.depth.value_counts().sort_index().to_dict())
x = D[(D.depth == 1) & (ab >= 2)]
P("\n  arrivals at qualifying-depth 1 but published-depth >=2: %s" % f(len(x)))
P("  arrivals at qualifying-depth >=2 but published-depth 1: %s"
  % f(len(D[(D.depth >= 2) & (ab == 1)])))
P("  -> the published row counts seasons that cannot populate a slot: sub-450-minute")
P("     seasons and seasons outside the 131-league scope. The representation can only")
P("     fill a slot from a qualifying season, so the second row is the architectural one.")

# -------------------------------------------------- (b) target behaviour by stratum
need = ['pid', 'season'] + NAMES
A = pd.read_parquet(os.path.join(SCR, 'p03_panel.parquet'), columns=need)
A['pid'] = A.pid.astype(str)
j = D.merge(A.rename(columns={'season': 'dest_season'}), on=['pid', 'dest_season'],
            how='left', suffixes=('', '_t'))
P("\n  destination-season metrics joined for %.2f%% of arrivals"
  % (100 * j[NAMES[0]].notna().mean()))
P("\n" + "=" * 112)
P("DESTINATION TARGETS — depth-1 arrivals vs depth 2-5 (approximated at the player-season")
P("grain; the real label is the destination spell, so read levels as indicative)")
P("=" * 112)
P("%-5s %-32s %9s %9s %9s %9s %8s %7s"
  % ('pos', 'target', 'n d1', 'mean d1', 'n d2-5', 'mean d2-5', 'gap/sd', 'valid%'))
rows = []
for pos, L in TARGETS.items():
    q = j[j.pos == pos]
    for m in L:
        a = q[q.depth == 1][m].dropna(); b = q[q.depth >= 2][m].dropna()
        sd = q[m].std()
        gap = (a.mean() - b.mean()) / sd if sd and sd == sd else np.nan
        valid = 100 * q[m].notna().mean()
        rows.append(dict(pos=pos, target=m, n1=len(a), n2=len(b), gap_sd=gap, valid=valid))
        P("%-5s %-32s %9s %9.3f %9s %9.3f %8.3f %6.1f%%"
          % (pos, m[:32], f(len(a)), a.mean(), f(len(b)), b.mean(), gap, valid))
R = pd.DataFrame(rows)
P("\n  |standardised gap| : mean %.3f | median %.3f | max %.3f (%s)"
  % (R.gap_sd.abs().mean(), R.gap_sd.abs().median(), R.gap_sd.abs().max(),
     R.loc[R.gap_sd.abs().idxmax(), 'target']))
P("  targets with |gap| >= 0.20 sd: %d of %d" % ((R.gap_sd.abs() >= 0.20).sum(), len(R)))
R.to_csv(os.path.join(SCR, 'd04_targets.csv'), index=False, encoding='utf-8')
P("\nwrote d04_targets.csv")
