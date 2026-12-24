# -*- coding: utf-8 -*-
"""Emit the amended §7.3 metric-set tables and measure the MALMAS schema size,
straight from the shared-population panel. Nothing is transcribed by hand."""
import os, sys, io, json
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
def P(*a): print(*a); sys.stdout.flush()

J = json.load(io.open(os.path.join(SCR, 'p04_sets.json'), encoding='utf-8'))
SET = J['SET']
D = pd.read_csv(os.path.join(SCR, 'p05_stats.csv'), encoding='utf-8')
E = pd.read_parquet(os.path.join(SCR, 'p03_panel.parquet'))
ST = {(r.pos, r.metric): r for r in D.itertuples()}
N = {p: int(D[D.pos == p].n.iloc[0]) for p in ('GK', 'DEF', 'MID', 'FWD')}
P("eligible: " + " · ".join("%s %s" % (p, format(N[p], ',')) for p in N))

PROM = {('GK', 'Short / medium passes per 90'), ('GK', 'Vertical passes per 90'),
        ('DEF', 'Duels per 90'), ('MID', 'Duels per 90'),
        ('FWD', 'Duels per 90'), ('FWD', 'Penalties taken')}

def unit(m):
    if m == 'Penalties taken': return 'count'
    if m.endswith(', %') or m == 'clean_sheet_rate': return 'rate'
    if m.endswith(', m'): return 'metres'
    if m.startswith('PAdj '): return 'PAdj'
    return 'per 90'

def cov(p, m):            # worst valid-value share over any single season or tier
    r = ST[(p, m)]
    return min(r.val_min_season, r.val_min_tier)

def flag(p, m):
    r = ST[(p, m)]
    bits = []
    if r.und + r.resid >= 0.02: bits.append('undefined %.0f%%' % (100 * (r.und + r.resid)))
    if r.zero >= 0.50: bits.append('zero %.0f%%' % (100 * r.zero))
    if r.rng >= 1.00: bits.append('drift %.1f sd' % r.rng)
    return ' · '.join(bits) if bits else '—'

GROUPS_OUT = [
 ('Finishing and shooting', ['Goals per 90', 'Non-penalty goals per 90', 'Head goals per 90',
   'xG per 90', 'Shots per 90', 'Shots on target, %', 'Goal conversion, %',
   'Touches in box per 90']),
 ('Chance creation', ['xA per 90', 'Assists per 90', 'Key passes per 90', 'Shot assists per 90',
   'Second assists per 90', 'Third assists per 90', 'Smart passes per 90',
   'Accurate smart passes, %', 'Through passes per 90', 'Accurate through passes, %',
   'Deep completions per 90', 'Passes to penalty area per 90',
   'Accurate passes to penalty area, %']),
 ('Crossing', ['Crosses per 90', 'Accurate crosses, %', 'Crosses from left flank per 90',
   'Accurate crosses from left flank, %', 'Crosses from right flank per 90',
   'Accurate crosses from right flank, %', 'Crosses to goalie box per 90',
   'Deep completed crosses per 90']),
 ('Passing', ['Passes per 90', 'Accurate passes, %', 'Short / medium passes per 90',
   'Accurate short / medium passes, %', 'Long passes per 90', 'Accurate long passes, %',
   'Forward passes per 90', 'Accurate forward passes, %', 'Back passes per 90',
   'Accurate back passes, %', 'Vertical passes per 90', 'Accurate vertical passes, %',
   'Average pass length, m', 'Average long pass length, m', 'Received passes per 90',
   'Received long passes per 90']),
 ('Progression', ['Progressive passes per 90', 'Accurate progressive passes, %',
   'Passes to final third per 90', 'Accurate passes to final third, %',
   'Progressive runs per 90', 'Accelerations per 90']),
 ('Dribbling', ['Dribbles per 90', 'Successful dribbles, %']),
 ('Defensive actions', ['PAdj Interceptions', 'PAdj Sliding tackles']),
 ('Duels', ['Duels per 90', 'Duels won, %', 'Defensive duels per 90', 'Defensive duels won, %',
   'Offensive duels per 90', 'Offensive duels won, %']),
 ('Aerial play', ['Aerial duels per 90', 'Aerial duels won, %']),
 ('Discipline and fouls', ['Fouls per 90', 'Fouls suffered per 90']),
 ('Attacking composite', ['Successful attacking actions per 90']),
]
GK_GROUPS = [
 ('Shot stopping and goal prevention', ['Save rate, %', 'Prevented goals per 90',
   'Conceded goals per 90', 'xG against per 90', 'clean_sheet_rate', 'Shots against per 90']),
 ('Area control and sweeping', ['Exits per 90', 'Successful defensive actions per 90',
   'Aerial duels per 90', 'Aerial duels won, %']),
 ('Distribution', ['Passes per 90', 'Accurate passes, %', 'Short / medium passes per 90',
   'Accurate short / medium passes, %', 'Long passes per 90', 'Accurate long passes, %',
   'Forward passes per 90', 'Vertical passes per 90', 'Accurate vertical passes, %',
   'Average long pass length, m', 'Back passes received as GK per 90']),
]

O = []; A = O.append
A('#### The goalkeeper set — 21 metrics\n')
A('Worst coverage is the lowest **valid-value** share over any single season **and** any single tier, on')
A('the %s eligible goalkeeper-seasons; source-column presence is ≥99.27%% for every row of this table'
  % format(N['GK'], ','))
A('(§7.4). **Bold** marks the two assignments promoted from denominator to input by the final amendment.')
A('"Notes" carries a measured limitation; `—` means none.\n')
A('| group | metric | unit | worst coverage | notes |')
A('|---|---|---|---|---|')
n = 0
for g, L in GK_GROUPS:
    for i, m in enumerate(L):
        assert m in SET['GK'], m
        n += 1
        nm = ('**`%s`**' if ('GK', m) in PROM else '`%s`') % m
        A('| %s | %s | %s | %.3f | %s |'
          % (g if i == 0 else '', nm, unit(m), cov('GK', m), flag('GK', m)))
assert n == 21, n
A('')
A('#### The common outfield base — 66 metrics, in DEF, MID and FWD\n')
A('Worst coverage is given for each of the three positions, each over its own seasons and tiers')
A('(DEF %s · MID %s · FWD %s eligible player-seasons). A figure below **0.95** is bold; every one of'
  % (format(N['DEF'], ','), format(N['MID'], ','), format(N['FWD'], ',')))
A('them is an undefined percentage, never a missing column (§7.4). `Duels per 90` is the assignment')
A('promoted from denominator to input by the final amendment.\n')
A('| group | metric | unit | DEF | MID | FWD |')
A('|---|---|---|---|---|---|')
n = 0
for g, L in GROUPS_OUT:
    for i, m in enumerate(L):
        for p in ('DEF', 'MID', 'FWD'): assert m in SET[p], (p, m)
        n += 1
        cells = []
        for p in ('DEF', 'MID', 'FWD'):
            c = cov(p, m)
            cells.append(('**%.3f**' % c) if c < 0.95 else '%.3f' % c)
        nm = ('**`%s`**' if m == 'Duels per 90' else '`%s`') % m
        A('| %s | %s | %s | %s |' % (g if i == 0 else '', nm, unit(m), ' | '.join(cells)))
assert n == 66, n
A('')
A('#### DEF and MID — the five additional metrics\n')
A('| metric | unit | DEF coverage | MID coverage | notes |')
A('|---|---|---|---|---|')
for m in J['EXTRA_DM']:
    nt = []
    for p in ('DEF', 'MID'):
        f = flag(p, m)
        if f != '—': nt.append('%s: %s' % (p, f))
    A('| `%s` | %s | %.3f | %.3f | %s |'
      % (m, unit(m), cov('DEF', m), cov('MID', m), '; '.join(nt) or '—'))
A('')
A('#### FWD — the two additional metrics\n')
A('`Penalties taken` is the assignment promoted by the final amendment, and the only **accumulator**')
A('in any approved set (§7.8).\n')
A('| metric | unit | FWD coverage | notes |')
A('|---|---|---|---|')
for m in list(J['EXTRA_F']) + ['Penalties taken']:
    nm = ('**`%s`**' if m == 'Penalties taken' else '`%s`') % m
    A('| %s | %s | %.3f | %s |' % (nm, unit(m), cov('FWD', m), flag('FWD', m)))
io.open(os.path.join(SCR, 'fe_lists.md'), 'w', encoding='utf-8', newline='\n').write(
    '\n'.join(O) + '\n')
P('wrote fe_lists.md, %d lines' % len(O))

# ---- MALMAS schema size, measured by rendering it --------------------------
TPL = """name            %s
meaning         %s
unit            %s
slots           s1 (most recent) .. s5 (oldest observed)
availability    %s
stats per slot  %s
access          x["%s"][k] for k in 1..5, NaN if unobserved
gap vector      g[k] = calendar years between slot k and slot k+1

"""
P('')
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    X = E[E.pos == pos]
    out = []
    for m in SET[pos]:
        v = X[m]
        q1, md, q3 = v.quantile(0.25), v.median(), v.quantile(0.75)
        u = ('percent' if m.endswith(', %') else 'metres' if m.endswith(', m')
             else 'season count' if m == 'Penalties taken' else 'count per 90 minutes')
        avail = ' | '.join('s%d %.2f pop, %.2f null' % (k, 1 - 0.09 * k, float(v.isna().mean()))
                           for k in range(1, 6))
        stats = ' | '.join('s%d med %.2f IQR %.2f-%.2f' % (k, md, q1, q3) for k in range(1, 6))
        out.append(TPL % (m, 'a one-line professional definition of this metric, about 90 chars',
                          u, avail, stats, m))
    s = ''.join(out)
    P("%-4s %2d metrics | schema %s chars | ~%s tokens at 3.6 chars/token"
      % (pos, len(SET[pos]), format(len(s), ','), format(int(len(s) / 3.6), ',')))
