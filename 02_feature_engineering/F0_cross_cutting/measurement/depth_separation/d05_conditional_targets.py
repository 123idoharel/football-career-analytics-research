# -*- coding: utf-8 -*-
"""The 36 destination targets, depth-1 vs depth-2-5, conditioned on destination season
and destination tier. Shows how much of the pooled difference is era and tier
composition rather than historical depth. Descriptive only — no model is fitted."""
import os, sys, pickle
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
def P(*a): print(*a); sys.stdout.flush()
pd.set_option('display.width', 260); pd.set_option('display.max_rows', 300)

S = pd.read_parquet(os.path.join(SCR, 'p01_scoreable.parquet')).sort_values(['pid', 'season'])
S['depth'] = (S.groupby('pid').cumcount() + 1).clip(upper=5)
DEPTH = S.set_index(['pid', 'season'])[['depth']]
SCOPE = pickle.load(open(os.path.join(SCR, 'x02_mv.pkl'), 'rb'))['scope']

D = pd.read_parquet(os.path.join(SCR, 'w05_dest_final.parquet'))
D['pid'] = D.pid.astype(str)
D = D[D.src_comp.isin(SCOPE) & D.dest_comp.isin(SCOPE)]
D = D.join(DEPTH, on=['pid', 'src_season'], rsuffix='_q')
D = D[D.depth_q.notna()].copy(); D['dq'] = D.depth_q.astype(int)

T = pd.read_csv(os.path.join(SCR, 'd04_targets.csv'), encoding='utf-8')
NAMES = sorted(T.target.unique())
A = pd.read_parquet(os.path.join(SCR, 'p03_panel.parquet'), columns=['pid', 'season'] + NAMES)
A['pid'] = A.pid.astype(str)
j = D.merge(A.rename(columns={'season': 'dest_season'}), on=['pid', 'dest_season'], how='left')
j['st'] = np.where(j.dq == 1, 'd1', 'd2-5')

out = []
for r in T.itertuples():
    q = j[j.pos == r.pos]
    sd = q[r.target].std()
    pooled = (q[q.st == 'd1'][r.target].mean() - q[q.st == 'd2-5'][r.target].mean()) / sd
    g = q.groupby(['dest_season', 'dest_tier', 'st'])[r.target].agg(['size', 'mean']).unstack('st')
    g.columns = ['%s_%s' % (a, b) for a, b in g.columns]
    g = g.dropna()
    g = g[g[['size_d1', 'size_d2-5']].min(axis=1) >= 25]      # usable cells only
    w = g[['size_d1', 'size_d2-5']].sum(axis=1)
    cond = np.average((g['mean_d1'] - g['mean_d2-5']) / sd, weights=w) if len(g) else np.nan
    out.append(dict(pos=r.pos, target=r.target, pooled_gap_sd=pooled,
                    conditional_gap_sd=cond, cells=len(g),
                    share_covered=float(w.sum() / len(q))))
O = pd.DataFrame(out)
P(O.round(3).to_string())
P("\nmean |pooled gap|      : %.3f sd" % O.pooled_gap_sd.abs().mean())
P("mean |conditional gap| : %.3f sd" % O.conditional_gap_sd.abs().dropna().mean())
P("targets >= 0.20 sd : pooled %d -> conditional %d"
  % ((O.pooled_gap_sd.abs() >= 0.2).sum(), (O.conditional_gap_sd.abs() >= 0.2).sum()))
P("median share of arrivals inside usable cells: %.2f" % O.share_covered.median())
O.to_csv(os.path.join(SCR, 'd05_conditional_targets.csv'), index=False, encoding='utf-8')
P("wrote d05_conditional_targets.csv")
