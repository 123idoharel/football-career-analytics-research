# -*- coding: utf-8 -*-
"""Historical depth of the market-value and destination populations, measured on the
authoritative shared population (427,558 / 111,935). Depth = number of observed
qualifying seasons at or before the anchor/source season, capped at five (§6.3)."""
import os, sys, io, pickle, json
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
def P(*a): print(*a); sys.stdout.flush()
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 300)
f = lambda n: format(int(n), ',')

# ---------------------------------------------------------------- shared population
S = pd.read_parquet(os.path.join(SCR, 'p01_scoreable.parquet'))
assert len(S) == 427558 and S.pid.nunique() == 111935, (len(S), S.pid.nunique())
P("shared eligible population: %s player-seasons / %s players" % (f(len(S)), f(S.pid.nunique())))

S = S.sort_values(['pid', 'season'])
S['rank'] = S.groupby('pid').cumcount() + 1          # 1 = player's first eligible season
S['depth'] = S['rank'].clip(upper=5)                 # five-slot window, §6.3
S['n_total'] = S.groupby('pid')['pid'].transform('size')
DEPTH = S.set_index(['pid', 'season'])[['depth', 'rank', 'pos', 'n_total']]
P("depth over the whole eligible panel: %s"
  % S.depth.value_counts().sort_index().to_dict())
P("  players whose entire career in the panel is ONE season: %s of %s (%.2f%%)"
  % (f((S.groupby('pid').size() == 1).sum()), f(S.pid.nunique()),
     100 * (S.groupby('pid').size() == 1).mean()))

# ---------------------------------------------------------------- scope
SCOPE = pickle.load(open(os.path.join(SCR, 'x02_mv.pkl'), 'rb'))['scope']
P("final common scope: %d leagues" % len(SCOPE))

OUT = {}

def report(label, D, keycols, poscol, extra=()):
    """D must carry pid, _season (anchor/source), _pos, depth."""
    n, npl = len(D), D.pid.nunique()
    d1 = D[D.depth == 1]; dm = D[D.depth >= 2]
    row = dict(objective=label, obs=n, players=npl,
               obs_d1=len(d1), players_d1=d1.pid.nunique(),
               obs_dm=len(dm), players_dm=dm.pid.nunique(),
               both=len(set(d1.pid) & set(dm.pid)))
    row['dist'] = D.depth.value_counts().sort_index().to_dict()
    row['dist_players'] = {int(k): int(D[D.depth == k].pid.nunique())
                           for k in sorted(D.depth.unique())}
    OUT[label] = row
    P("\n" + "=" * 104)
    P("%s  —  %s observations / %s players" % (label, f(n), f(npl)))
    P("=" * 104)
    P("  depth distribution (observations): %s" % row['dist'])
    P("  depth distribution (players)     : %s" % row['dist_players'])
    P("  EXACTLY ONE SEASON : %8s obs (%5.2f%%) | %7s players (%5.2f%%)"
      % (f(len(d1)), 100 * len(d1) / n, f(d1.pid.nunique()), 100 * d1.pid.nunique() / npl))
    P("  TWO TO FIVE        : %8s obs (%5.2f%%) | %7s players (%5.2f%%)"
      % (f(len(dm)), 100 * len(dm) / n, f(dm.pid.nunique()), 100 * dm.pid.nunique() / npl))
    P("  players appearing in BOTH strata : %s (%.2f%% of all players)"
      % (f(row['both']), 100 * row['both'] / npl))
    P("\n  by position:")
    P("  %-5s %10s %10s %7s | %10s %10s %7s | %9s"
      % ('pos', 'obs d1', 'players d1', '%obs', 'obs 2-5', 'players 2-5', '%obs', 'obs total'))
    for p in ['GK', 'DEF', 'MID', 'FWD', 'ATT']:
        q = D[D[poscol] == p]
        if not len(q): continue
        a, b = q[q.depth == 1], q[q.depth >= 2]
        P("  %-5s %10s %10s %6.1f%% | %10s %10s %6.1f%% | %9s"
          % (p, f(len(a)), f(a.pid.nunique()), 100 * len(a) / len(q),
             f(len(b)), f(b.pid.nunique()), 100 * len(b) / len(q), f(len(q))))
        OUT['%s|%s' % (label, p)] = dict(
            obs=len(q), players=q.pid.nunique(), obs_d1=len(a), players_d1=a.pid.nunique(),
            obs_dm=len(b), players_dm=b.pid.nunique(),
            dist={int(k): int(v) for k, v in q.depth.value_counts().sort_index().items()},
            dist_players={int(k): int(q[q.depth == k].pid.nunique())
                          for k in sorted(q.depth.unique())})
    P("\n  depth × position (observations):")
    P(pd.crosstab(D[poscol], D.depth).to_string())
    return D

# ================================================================ MARKET VALUE
MV = pickle.load(open(os.path.join(SCR, 'y01_mv.pkl'), 'rb'))
EXP = {1: 240019, 2: 190232, 3: 148987}
MVD = {}
for H in (1, 2, 3):
    k = MV[H].copy()
    assert len(k) == EXP[H], (H, len(k))
    k['pid'] = k.pid.astype(str)
    j = k.join(DEPTH, on=['pid', 'year'])
    miss = j.depth.isna()
    P("\n+%dy: anchors not matched in the eligible panel: %s (%.3f%%)"
      % (H, f(miss.sum()), 100 * miss.mean()))
    if miss.sum():
        P("     unmatched by anchor season: %s"
          % j[miss].year.value_counts().sort_index().to_dict())
    j = j[~miss].copy()
    j['depth'] = j.depth.astype(int)
    MVD[H] = report('Market value +%dy' % H, j, ['pid', 'year'], 'pos')

# ================================================================ DESTINATION
D = pd.read_parquet(os.path.join(SCR, 'w05_dest_final.parquet'))
D['pid'] = D.pid.astype(str)
D = D[D.src_comp.isin(SCOPE) & D.dest_comp.isin(SCOPE)].copy()
P("\ndestination population after the final scope: %s arrivals / %s players"
  % (f(len(D)), f(D.pid.nunique())))
D = D.rename(columns={'depth': 'depth_asbuilt'})
j = D.join(DEPTH.rename(columns={'pos': 'pos_panel'}), on=['pid', 'src_season'])
miss = j.depth.isna()
P("  arrivals whose source season is not an eligible player-season: %s (%.3f%%)"
  % (f(miss.sum()), 100 * miss.mean()))
if miss.sum():
    P("    by source season: %s" % j[miss].src_season.value_counts().sort_index().to_dict())
    P("    by kind         : %s" % j[miss].kind.value_counts().to_dict())
j2 = j[~miss].copy(); j2['depth'] = j2.depth.astype(int)
agree = (j2.depth == j2.depth_asbuilt.clip(upper=5)).mean()
P("  agreement with the as-built depth column: %.2f%%" % (100 * agree))
P("  as-built depth distribution : %s"
  % j2.depth_asbuilt.clip(upper=5).value_counts().sort_index().to_dict())
report('Destination performance', j2, ['pid', 'src_season'], 'pos')

json.dump(OUT, io.open(os.path.join(SCR, 'd01_depth.json'), 'w', encoding='utf-8'),
          indent=1, default=int)
P("\nwrote d01_depth.json")
