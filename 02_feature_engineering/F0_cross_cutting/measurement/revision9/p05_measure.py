# -*- coding: utf-8 -*-
"""Measure the amended sets on the shared population (427,558 rows).

Three distinct availability notions are kept apart, per the final brief:
  SRC  source-column presence   - a source row of the player-season carried a value
  VAL  valid numerical value    - the consolidated metric is a real number
  UND  undefined percentage     - SRC but not VAL because the denominator events
                                  never occurred (no penalty taken, no save faced)
Plus: exact-zero saturation, historical comparability, redundancy, structure,
dimensionality, and the 36-target check."""
import os, sys, json, itertools
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')

J = json.load(open(os.path.join(SCR, 'p04_sets.json'), encoding='utf-8'))
SET, BASE, EDM, EF, PROMOTED = J['SET'], J['BASE'], J['EXTRA_DM'], J['EXTRA_F'], J['PROMOTED']
POS = ['GK', 'DEF', 'MID', 'FWD']
E = pd.read_parquet(os.path.join(SCR, 'p03_panel.parquet'))
P("panel %s rows / %s players" % (F(len(E)), F(E.pid.nunique())))

ACC = {'Goals', 'Assists', 'xG', 'xA', 'Non-penalty goals', 'Head goals', 'Shots',
       'Yellow cards', 'Red cards', 'Conceded goals', 'Shots against', 'Clean sheets',
       'xG against', 'Prevented goals', 'Penalties taken'}
def family(m):
    if m == 'clean_sheet_rate': return 'derived'
    if m in ACC: return 'accumulator'
    if m.endswith(', %'): return 'percentage'
    if m.startswith('Average '): return 'volume-weighted average'
    if m.startswith('PAdj '): return 'possession-adjusted'
    return 'per 90'

STAT, ROWS = {}, []
for p in POS:
    G = E[E.pos == p]
    n = len(G)
    for m in SET[p]:
        src = G['__src__' + m] if ('__src__' + m) in G.columns else G[m].notna()
        src = src.fillna(False).astype(bool)
        val = G[m].notna()
        cov_src, cov_val = float(src.mean()), float(val.mean())
        und = 0.0
        dcol = '__den__' + m
        if dcol in G.columns:
            gap = src & ~val
            den = G[dcol]
            und = float((gap & (den.isna() | (den <= 0))).mean())
            resid = float((gap & (den > 0)).mean())
        else:
            resid = float((src & ~val).mean())
        v = G.loc[val, m]
        zero = float((v == 0).mean()) if len(v) else np.nan
        # historical comparability: range of season means in units of the metric's own sd
        sm = G.loc[val].groupby('season')[m].mean()
        sd = float(v.std())
        rng = float((sm.max() - sm.min()) / sd) if sd and sd == sd and sd > 0 else np.nan
        # per-season and per-tier worst SRC and VAL
        s_src = G.groupby('season').apply(lambda d, m=m: float(
            (d['__src__' + m] if ('__src__' + m) in d.columns else d[m].notna()).fillna(False).mean()))
        t_val = G.groupby('tier')[m].apply(lambda s: float(s.notna().mean()))
        s_val = G.groupby('season')[m].apply(lambda s: float(s.notna().mean()))
        STAT[(p, m)] = dict(n=n, src=cov_src, val=cov_val, und=und, resid=resid,
                            zero=zero, rng=rng, fam=family(m),
                            src_min_season=float(s_src.min()),
                            val_min_season=float(s_val.min()),
                            val_min_tier=float(t_val.min()))
        ROWS.append(dict(pos=p, metric=m, **STAT[(p, m)]))
D = pd.DataFrame(ROWS)
D.to_csv(os.path.join(SCR, 'p05_stats.csv'), index=False, encoding='utf-8')

P("\n=== 1. AVAILABILITY, THREE WAYS =========================================")
P("%-5s %6s %22s %22s %18s" % ('pos', 'n', 'min SRC (presence)', 'min VAL (numeric)',
                               'metrics VAL<0.95'))
for p in POS:
    d = D[D.pos == p]
    i = d.src.idxmin(); j = d.val.idxmin()
    P("%-5s %6d  %.4f %-14s %.4f %-14s %2d of %d"
      % (p, d.n.iloc[0], d.src.min(), '(' + D.metric[i][:13] + ')',
         d.val.min(), '(' + D.metric[j][:13] + ')', int((d.val < 0.95).sum()), len(d)))
P("\nSRC below 0.999 anywhere:")
for _, r in D[D.src < 0.999].sort_values('src').iterrows():
    P("   %-4s %-42s SRC %.4f  (worst season %.4f)" % (r.pos, r.metric, r.src, r.src_min_season))
P("\nevery metric: SRC - VAL fully explained by zero-denominator?  max residual = %.6f"
  % D.resid.max())
P("\nthe percentages whose VAL is far below SRC (undefined for lack of events):")
for _, r in D[(D.src - D.val) > 0.01].sort_values('val').iterrows():
    P("   %-4s %-42s SRC %.4f  VAL %.4f  undefined %.4f" % (r.pos, r.metric, r.src, r.val, r.und))

P("\n=== 2. EXACT-ZERO SATURATION ============================================")
for p in POS:
    d = D[(D.pos == p) & (D.zero >= 0.50)].sort_values('zero', ascending=False)
    P("%-4s  %d metrics >= 50%% exact zeros" % (p, len(d)))
    for _, r in d.iterrows():
        P("        %-42s %.3f" % (r.metric, r.zero))

P("\n=== 3. HISTORICAL COMPARABILITY (season-mean range, own sd) =============")
for p in POS:
    d = D[(D.pos == p) & (D.rng >= 1.00)].sort_values('rng', ascending=False)
    P("%-4s  %d of %d metrics >= 1.00 sd" % (p, len(d), int((D.pos == p).sum())))
    for _, r in d.iterrows():
        P("        %-42s %.2f sd" % (r.metric, r.rng))
for m in ('Interceptions per 90', 'PAdj Interceptions'):
    P("   check  DEF %-28s %.2f sd" % (m, STAT[('DEF', m)]['rng']))

P("\n=== 4. REDUNDANCY (single-spell player-seasons, |r| >= 0.90) ============")
SS = E[E.nrows == 1]
P("single-spell rows: %s (%.1f%% of the population)" % (F(len(SS)), 100 * len(SS) / len(E)))
RED = {}
for p in POS:
    G = SS[SS.pos == p]
    C = G[SET[p]].corr()
    pairs = []
    for a, b in itertools.combinations(SET[p], 2):
        r = C.loc[a, b]
        if pd.notna(r) and abs(r) >= 0.90: pairs.append((abs(r), a, b, r))
    pairs.sort(reverse=True)
    RED[p] = [(a, b, round(float(r), 3)) for _, a, b, r in pairs]
    P("%-4s  %2d pairs  | top: %s" % (p, len(pairs),
        " ; ".join("%s ~ %s %.3f" % (a, b, r) for _, a, b, r in pairs[:3]) or '-'))

P("\n=== 5. SHARED STRUCTURE =================================================")
S = {p: set(SET[p]) for p in POS}
allf = set.intersection(*S.values())
P("in all four sets: %d -> %s" % (len(allf), sorted(allf)))
cnt = {}
for p in POS:
    for m in SET[p]: cnt[m] = cnt.get(m, 0) + 1
from collections import Counter
P("names by number of sets: %s" % dict(sorted(Counter(cnt.values()).items(), reverse=True)))
for a, b in itertools.combinations(POS, 2):
    P("   %s n %s = %d" % (a, b, len(S[a] & S[b])))

P("\n=== 6. DIMENSIONALITY ===================================================")
STRUCT = 12
for p in POS:
    k = len(SET[p])
    P("%-4s  metrics %3d | RS1 cell %3d (metric+flag) | 5-season cell %4d | +struct %4d"
      % (p, k, 2 * k + STRUCT, 5 * 2 * k, 5 * 2 * k + STRUCT))

P("\n=== 7. THE 36 DESTINATION TARGETS =======================================")
TG = {'GK': ['Conceded goals per 90', 'Shots against per 90', 'Exits per 90',
             'Accurate passes, %', 'Passes per 90', 'Forward passes per 90'],
      'DEF': ['Accurate passes, %', 'Progressive passes per 90', 'Passes per 90',
              'Forward passes per 90', 'Defensive duels per 90', 'Defensive duels won, %',
              'Aerial duels per 90', 'Aerial duels won, %', 'Interceptions per 90',
              'Sliding tackles per 90'],
      'MID': ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
              'Key passes per 90', 'Smart passes per 90', 'Progressive runs per 90',
              'Defensive duels per 90', 'Defensive duels won, %', 'Interceptions per 90',
              'Duels won, %'],
      'FWD': ['xG per 90', 'Goals per 90', 'Shots per 90', 'Touches in box per 90',
              'xA per 90', 'Key passes per 90', 'Dribbles per 90', 'Progressive runs per 90',
              'Offensive duels per 90', 'Offensive duels won, %']}
tot = 0
for p in POS:
    gap = [m for m in TG[p] if m not in S[p]]
    tot += len(TG[p])
    P("%-4s %2d targets  uncovered: %s" % (p, len(TG[p]), gap or 'none'))
P("total targets %d   distinct names %d" % (tot, len(set().union(*[set(v) for v in TG.values()]))))

json.dump({'stat': {'%s|%s' % k: v for k, v in STAT.items()}, 'red': RED},
          open(os.path.join(SCR, 'p05_stats.json'), 'w', encoding='utf-8'), indent=1)
P("\nsaved -> p05_stats.csv / p05_stats.json")
