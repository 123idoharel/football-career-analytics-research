# -*- coding: utf-8 -*-
"""Does the depth-1 / depth-2-5 difference survive conditioning on the information a
unified representation already carries (age, tier, season)? Descriptive only — no model
is trained. Also: what the Version A/B precedent actually is, measured."""
import os, sys, pickle
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
ROOT = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
def P(*a): print(*a); sys.stdout.flush()
pd.set_option('display.width', 260); pd.set_option('display.max_rows', 300)
f = lambda n: format(int(n), ',')

S = pd.read_parquet(os.path.join(SCR, 'p01_scoreable.parquet')).sort_values(['pid', 'season'])
S['rank'] = S.groupby('pid').cumcount() + 1
S['depth'] = S['rank'].clip(upper=5)
DEPTH = S.set_index(['pid', 'season'])[['depth', 'pos']]
T = pd.read_csv(os.path.join(ROOT, 'tiers', 'league_tiers.csv'), encoding='utf-8-sig')
TMAP = dict(zip(T.competition, T.tier))
MV = pickle.load(open(os.path.join(SCR, 'y01_mv.pkl'), 'rb'))

AGEB = [(0, 21, '<=21'), (22, 23, '22-23'), (24, 25, '24-25'), (26, 27, '26-27'),
        (28, 29, '28-29'), (30, 99, '>=30')]
def ageband(a):
    for lo, hi, nm in AGEB:
        if lo <= a <= hi: return nm
    return 'na'

for H in (1, 2, 3):
    k = MV[H].copy(); k['pid'] = k.pid.astype(str)
    k = k.join(DEPTH, on=['pid', 'year'])
    k = k[k.depth.notna()].copy(); k['depth'] = k.depth.astype(int)
    k['tier'] = k.raw_league.map(TMAP)
    k['ab'] = k.age.apply(ageband)
    k['strat'] = np.where(k.depth == 1, 'd1', 'd2-5')
    k['tb'] = np.where(k.tier <= 2, 'tier1-2', np.where(k.tier <= 5, 'tier3-5', 'tier6-8'))
    P("\n" + "=" * 112)
    P("MARKET VALUE +%dy — mean log-growth by age band and depth stratum" % H)
    P("=" * 112)
    g = k.groupby(['ab', 'strat']).y.agg(['size', 'mean', 'std']).unstack('strat')
    g.columns = ['%s_%s' % (a, b) for a, b in g.columns]
    g['gap'] = g.get('mean_d1') - g.get('mean_d2-5')
    P(g.round(4).to_string())
    P("  unconditional gap: %.4f | mean |gap| within age bands (size-weighted): %.4f"
      % (k[k.strat == 'd1'].y.mean() - k[k.strat == 'd2-5'].y.mean(),
         np.average(g['gap'].abs().dropna(),
                    weights=g.loc[g['gap'].notna(), ['size_d1', 'size_d2-5']].sum(axis=1))))
    P("\n  mean log-growth by age band x tier band x stratum (gap column):")
    h = k.groupby(['ab', 'tb', 'strat']).y.agg(['size', 'mean']).unstack('strat')
    h.columns = ['%s_%s' % (a, b) for a, b in h.columns]
    h['gap'] = h['mean_d1'] - h['mean_d2-5']
    P(h.round(4).to_string())
    ok = h[['size_d1', 'size_d2-5']].min(axis=1) >= 200
    P("  cells with >=200 on both sides: %d of %d | mean |gap| there: %.4f"
      % (ok.sum(), len(h), h.loc[ok, 'gap'].abs().mean()))
    # variance share: how much of y's variance is explained by the stratum alone,
    # and by the stratum once age band and tier band are known
    def eta2(df, by):
        gm = df.y.mean()
        ss_t = ((df.y - gm) ** 2).sum()
        ss_b = df.groupby(by).y.apply(lambda s: len(s) * (s.mean() - gm) ** 2).sum()
        return ss_b / ss_t
    P("\n  share of target variance explained (eta^2):")
    P("    stratum alone                        : %.5f" % eta2(k, 'strat'))
    P("    age band alone                       : %.5f" % eta2(k, 'ab'))
    P("    age band x tier band                 : %.5f" % eta2(k, ['ab', 'tb']))
    P("    age band x tier band x stratum       : %.5f" % eta2(k, ['ab', 'tb', 'strat']))
    P("    -> stratum adds %.5f on top of age x tier"
      % (eta2(k, ['ab', 'tb', 'strat']) - eta2(k, ['ab', 'tb'])))
    P("    depth (5 levels) x age band x tier   : %.5f" % eta2(k, ['ab', 'tb', 'depth']))

# ----------------------------------------------------------- classification precedent
P("\n" + "=" * 112)
P("THE CLASSIFICATION PRECEDENT — what RS1 means there, measured")
P("=" * 112)
V = pickle.load(open(os.path.join(SCR, 'v01_gate.pkl'), 'rb'))
P("v01_gate.pkl keys: %s" % (list(V.keys())[:12] if hasattr(V, 'keys') else type(V)))
