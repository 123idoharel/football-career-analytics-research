# -*- coding: utf-8 -*-
"""What missingness would actually remain in the FINAL vector under each architecture.
For depth-adaptive history features (reductions over available slots), measure how many
observations can support them at depths 2-5, separating structural depth from genuine
metric/economic gaps."""
import os, sys, io, json, pickle
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
def P(*a): print(*a); sys.stdout.flush()
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
f = lambda n: format(int(n), ',')

# representative metrics: two high-coverage, three with known undefined shares (§7.4)
METRICS = ['Passes per 90', 'Accurate passes, %', 'Duels per 90',
           'Accurate smart passes, %', 'Penalty conversion, %', 'Average long pass length, m']

S = pd.read_parquet(os.path.join(SCR, 'p01_scoreable.parquet')).sort_values(['pid', 'season'])
S['rank'] = S.groupby('pid').cumcount() + 1
S['depth'] = S['rank'].clip(upper=5)
A = pd.read_parquet(os.path.join(SCR, 'p03_panel.parquet'),
                    columns=['pid', 'season', 'pos'] + METRICS)
A['pid'] = A.pid.astype(str)
X = S.merge(A.drop(columns=['pos']), on=['pid', 'season'], how='left')
assert len(X) == 427558

# economic information at the player-season (market value), the other history input
M = pd.read_parquet(os.path.join(SCR, 'mv_panel.parquet'), columns=['pid', 'year', 'mv_end_eur'])
M['pid'] = M.pid.astype(str)
MV = (M[M.mv_end_eur > 0].groupby(['pid', 'year']).mv_end_eur.max().rename('mv')
      .reset_index().rename(columns={'year': 'season'}))
X = X.merge(MV, on=['pid', 'season'], how='left')

# rolling count of DEFINED values over the five-slot window (current + four prior)
P("rolling five-slot definedness per metric ...")
G = X.pid
for c in METRICS + ['mv']:
    dfn = X[c].notna().astype('int32')
    cs = dfn.groupby(G).cumsum()
    X['nd_' + c] = (cs - cs.groupby(G).shift(5).fillna(0)).astype('int32')
W = X.set_index(['pid', 'season'])

def ladder(label, keys, poscol=None):
    d = W.reindex(keys)
    d = d[d.depth.notna()]
    P("\n" + "=" * 108)
    P("%s — %s observations" % (label, f(len(d))))
    P("=" * 108)
    multi = d[d.depth >= 2]
    P("  A depth-ADAPTIVE history feature (reduction over available slots, min_slots=2)")
    P("  is computable for:")
    P("    %-34s %12s %12s" % ('', 'all obs', 'depth 2-5'))
    P("    %-34s %11.2f%% %11.2f%%" % ('structurally (>=2 observed seasons)',
                                       100 * (d.depth >= 2).mean(), 100.0))
    for c in METRICS:
        col = 'nd_' + c
        P("    %-34s %11.2f%% %11.2f%%"
          % ('>=2 defined values of %s' % c[:26],
             100 * (d[col] >= 2).mean(), 100 * (multi[col] >= 2).mean()))
    P("    %-34s %11.2f%% %11.2f%%" % ('>=2 valuations (economic history)',
                                       100 * (d.nd_mv >= 2).mean(), 100 * (multi.nd_mv >= 2).mean()))
    P("    %-34s %11.2f%% %11.2f%%" % ('>=1 valuation at all',
                                       100 * (d.nd_mv >= 1).mean(), 100 * (multi.nd_mv >= 1).mean()))
    P("\n  A FIXED five-slot expression is computable for: %.2f%% (all) | %.2f%% (depth 2-5)"
      % (100 * (d.depth >= 5).mean(), 100 * (multi.depth >= 5).mean()))
    return d, multi

# market value anchors
Y = pickle.load(open(os.path.join(SCR, 'y01_mv.pkl'), 'rb'))
for H in (1, 2, 3):
    k = Y[H].copy(); k['pid'] = k.pid.astype(str)
    ladder('Market value +%dy anchors' % H,
           pd.MultiIndex.from_arrays([k.pid, k.year.astype(int)]))

# destination arrivals
SCOPE = pickle.load(open(os.path.join(SCR, 'x02_mv.pkl'), 'rb'))['scope']
D = pd.read_parquet(os.path.join(SCR, 'w05_dest_final.parquet'))
D['pid'] = D.pid.astype(str)
D = D[D.src_comp.isin(SCOPE) & D.dest_comp.isin(SCOPE)]
ladder('Destination arrivals (source season)',
       pd.MultiIndex.from_arrays([D.pid, D.src_season.astype(int)]))

# ---- the competitive-context history the brief names: tier changes, previous moves
P("\n" + "=" * 108)
P("COMPETITIVE-CONTEXT AND TRANSITION HISTORY — computable at depth 2-5?")
P("=" * 108)
T = pd.read_csv(r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
                r"\סדנת הכנה לפרוייקט\Full Project\Final Data\tiers\league_tiers.csv",
                encoding='utf-8-sig')
P("  tier is a time-invariant property of the competition (194 rows, §2.1), so a tier")
P("  trajectory is defined whenever two seasons are observed: 100%% of the depth 2-5 stratum.")
P("  previous transitions: measured on the arrival population itself —")
Dp = D.sort_values(['pid', 'src_season'])
Dp['prev_arrivals'] = Dp.groupby('pid').cumcount()
P("    arrivals with >=1 earlier observed arrival: %s (%.1f%%)"
  % (f((Dp.prev_arrivals >= 1).sum()), 100 * (Dp.prev_arrivals >= 1).mean()))
S2 = S.set_index(['pid', 'season'])
# w05_dest_final already carries a 'depth' column of its own (counted on any season with
# minutes > 0, §3.3); drop it so the qualifying-season depth of S is the one used here.
Dp = Dp.drop(columns=['depth']).join(S2[['depth']], on=['pid', 'src_season'])
m2 = Dp[Dp.depth >= 2]
P("    within the depth 2-5 stratum                : %s (%.1f%%)"
  % (f((m2.prev_arrivals >= 1).sum()), 100 * (m2.prev_arrivals >= 1).mean()))
d1 = Dp[Dp.depth == 1]
P("    within the depth-1 stratum                  : %s (%.1f%%)"
  % (f((d1.prev_arrivals >= 1).sum()), 100 * (d1.prev_arrivals >= 1).mean()))
