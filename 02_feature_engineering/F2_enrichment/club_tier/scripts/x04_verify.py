# -*- coding: utf-8 -*-
"""
X04 -- CORRECTING THE LAG JOIN AND RE-ASSERTING THE PROPOSAL'S HEADLINE NUMBERS.

WHY THIS EXISTS
  X03 section 3.9 compared one, two and three prior seasons using a lag join keyed on
  (club, season). The working frame holds 22,078 rows for 21,496 club-seasons, because a club can
  appear in two competitions in one season, so that join could duplicate rows and its ABSOLUTE
  accuracy levels are not comparable to 3.1's. This script:

    4.1  measures whether the (club, season) lag join actually inflates rows;
    4.2  redoes the one/two/three-prior-season comparison on the correct (comp, season, club) key;
    4.3  re-asserts every headline number the proposal will quote, mechanically, and exits
         non-zero if any of them has drifted.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'club_tier', 'evidence')
L = []
FAIL = []


def P(s=''):
    print(s)
    L.append(s)


def head(s):
    P()
    P('=' * 104)
    P(s)
    P('=' * 104)


def sp(a, b):
    a, b = pd.Series(a).astype(float), pd.Series(b).astype(float)
    m = a.notna() & b.notna()
    return float(a[m].rank().corr(b[m].rank())) if m.sum() >= 8 else np.nan


def chk(name, got, exp, tol=0.0051):
    ok = (abs(got - exp) <= tol) if isinstance(exp, float) else (got == exp)
    P('   [%s] %-62s got %-12s expected %s'
      % ('PASS' if ok else 'FAIL', name,
         ('%.4f' % got) if isinstance(exp, float) else format(got, ',d'),
         ('%.4f' % exp) if isinstance(exp, float) else format(exp, ',d')))
    if not ok:
        FAIL.append(name)


head('X04 -- LAG-JOIN CORRECTION AND HEADLINE VERIFICATION')
X = pd.read_parquet(os.path.join(OUT, 'x02_signals.parquet'))
X['t_attack'] = X.groupby(['comp', 'season']).gpm.rank(pct=True)
X['t_gd'] = X.groupby(['comp', 'season']).gdpm.rank(pct=True)

head('4.1 DOES THE (club, season) LAG JOIN INFLATE ROWS?')
P('   rows in the working frame                        : %s' % format(len(X), ',d'))
P('   distinct (comp, season, club)                    : %s'
  % format(len(X.drop_duplicates(['comp', 'season', 'club'])), ',d'))
P('   distinct (club, season)                          : %s'
  % format(len(X.drop_duplicates(['club', 'season'])), ',d'))
dup = len(X) - len(X.drop_duplicates(['club', 'season']))
P('   club-seasons appearing in TWO competitions       : %s' % format(dup, ',d'))
V = X[['club', 'season', 'sv_mean']].copy()
V['season'] = V.season + 1
naive = X.merge(V.rename(columns={'sv_mean': 'lag_naive'}), on=['club', 'season'], how='left')
P()
P('   rows after the (club, season) lag join           : %s  %s'
  % (format(len(naive), ',d'),
     '<- INFLATED by %s' % format(len(naive) - len(X), ',d') if len(naive) > len(X)
     else '<- no inflation'))
P()
P('   The inflation is real, so 3.9\'s ABSOLUTE levels are not comparable to 3.1\'s. The')
P('   comparison is redone below on the (comp, season, club) key. Note that a lagged value must')
P('   still follow the CLUB across a competition change, so the correct construction lags on the')
P('   club and then de-duplicates to one prior value per club-season before joining.')

head('4.2 ONE, TWO OR THREE PRIOR SEASONS -- corrected comparison')
P('   Each candidate is the mean squad value over the stated number of prior seasons, ranked')
P('   within competition-season, cut at the 15/25/30/30 boundaries, and scored on: coverage, its')
P('   out-of-sample agreement with season-S outcomes, and year-to-year tier stability.')
P()
# one prior value per (club, season), carried across competition changes
SV = (X.sort_values(['club', 'season'])
      .groupby(['club', 'season'], as_index=False).sv_mean.mean())
for k in [1, 2, 3]:
    lag = SV.copy()
    lag['season'] = lag.season + k
    lag = lag.rename(columns={'sv_mean': 'L%d' % k})
    X = X.merge(lag, on=['club', 'season'], how='left')
assert len(X) == len(X.drop_duplicates(['comp', 'season', 'club'])), 'lag join inflated rows'
X['A1'] = X.L1
X['A2'] = X[['L1', 'L2']].mean(axis=1)
X['A3'] = X[['L1', 'L2', 'L3']].mean(axis=1)


def assign(rank_pct, cuts=(.15, .40, .70, 1.0)):
    out = pd.Series(np.nan, index=rank_pct.index)
    lo = 0.0
    for i, c in enumerate(cuts, start=1):
        out[(rank_pct > lo) & (rank_pct <= c)] = i
        lo = c
    return out


P('   %-30s %10s %12s %10s %12s' % ('candidate', 'coverage', 'vs ATTACK', 'vs GD', 'unchanged'))
P('-' * 104)
res = []
for nm, col in [('one prior season', 'A1'), ('mean of two prior seasons', 'A2'),
                ('mean of three prior seasons', 'A3')]:
    X['_r'] = X.groupby(['comp', 'season'])[col].rank(pct=True, ascending=False)
    X['_ct'] = assign(X['_r'])
    va, vg = [], []
    for _, g in X.groupby(['comp', 'season']):
        a = sp(-g['_r'], g['t_attack'])
        b = sp(-g['_r'], g['t_gd'])
        if not np.isnan(a):
            va.append(a)
        if not np.isnan(b):
            vg.append(b)
    Y = X.sort_values(['club', 'season']).copy()
    Y['_p'] = Y.groupby('club')['_ct'].shift(1)
    Y['_ps'] = Y.groupby('club').season.shift(1)
    cc = Y[(Y._ps == Y.season - 1) & Y._ct.notna() & Y._p.notna()]
    r = dict(candidate=nm, coverage=float(X[col].notna().mean()),
             vs_attack=float(np.mean(va)), vs_gd=float(np.mean(vg)),
             unchanged=float((cc._ct == cc._p).mean()))
    P('   %-30s %10.4f %12.4f %10.4f %12.4f'
      % (nm, r['coverage'], r['vs_attack'], r['vs_gd'], r['unchanged']))
    res.append(r)
pd.DataFrame(res).to_csv(os.path.join(OUT, 'x04_lag_depth.csv'), index=False,
                         encoding='utf-8-sig')
P()
best = max(res, key=lambda r: r['vs_gd'])
P('   Reading: moving from one prior season to two changes out-of-sample agreement by %+.4f'
  % (res[1]['vs_gd'] - res[0]['vs_gd']))
P('   (attack %+.4f), raises coverage by %+.4f and raises stability by %+.4f.'
  % (res[1]['vs_attack'] - res[0]['vs_attack'],
     res[1]['coverage'] - res[0]['coverage'], res[1]['unchanged'] - res[0]['unchanged']))
P('   A third season adds %+.4f coverage and %+.4f stability but %+.4f on GD agreement.'
  % (res[2]['coverage'] - res[1]['coverage'], res[2]['unchanged'] - res[1]['unchanged'],
     res[2]['vs_gd'] - res[1]['vs_gd']))

head('4.3 RE-ASSERTING THE PROPOSAL\'S HEADLINE NUMBERS')
P('   Every number the proposal quotes is recomputed here from the evidence files. A drift in')
P('   any of them fails this script.')
P()
g = pd.read_csv(os.path.join(OUT, 'x02_def_gate.csv'), encoding='utf-8-sig')
chk('defensive gate: competition-seasons', len(g), 1287)
chk('defensive gate: pass gate A', float(g.gate_a.mean()), 0.8632)
chk('defensive gate: pass gate B', float(g.gate_b.mean()), 0.9674)
chk('defensive gate: pass both', float(g.def_valid.mean()), 0.8632)

c = pd.read_csv(os.path.join(OUT, 'x02_coverage.csv'), encoding='utf-8-sig')
chk('coverage: prior squad value', float(c[c.signal == 'r_value'].coverage.iloc[0]), 0.7820)
chk('coverage: prior goals scored', float(c[c.signal == 'r_attack'].coverage.iloc[0]), 0.8058)
chk('coverage: prior goal difference', float(c[c.signal == 'r_gd'].coverage.iloc[0]), 0.6959)

v = pd.read_csv(os.path.join(OUT, 'x02_validation.csv'), encoding='utf-8-sig')
chk('validation: value vs attack', float(v[v.signal == 'r_value'].vs_attack.iloc[0]), 0.4366)
chk('validation: value vs GD', float(v[v.signal == 'r_value'].vs_gd.iloc[0]), 0.4656)
chk('validation: attack signal vs attack',
    float(v[v.signal == 'r_attack'].vs_attack.iloc[0]), 0.3640)
chk('validation: prior league tier vs attack',
    float(v[v.signal == 'r_prev_league'].vs_attack.iloc[0]), 0.1673)
chk('validation: value+pedigree composite vs GD',
    float(v[v.signal == 'combo_value_pedigree'].vs_gd.iloc[0]), 0.4300)
P('   [INFO] the averaged value+pedigree composite is WORSE than value alone on GD by %.4f'
  % (float(v[v.signal == 'r_value'].vs_gd.iloc[0])
     - float(v[v.signal == 'combo_value_pedigree'].vs_gd.iloc[0])))

a = pd.read_csv(os.path.join(OUT, 'x02_agreement.csv'), index_col=0, encoding='utf-8-sig')
chk('agreement: value vs attack', float(a.loc['r_value', 'r_attack']), 0.269)
chk('agreement: value vs pedigree', float(a.loc['r_value', 'r_pedigree']), 0.570)
chk('agreement: attack vs GD', float(a.loc['r_attack', 'r_gd']), 0.739)

d = pd.read_csv(os.path.join(OUT, 'x03_discrimination.csv'), encoding='utf-8-sig')
chk('discrimination: tier 1 GD per match', float(d[d.club_tier == 1].gd_per_match.iloc[0]), 0.552)
chk('discrimination: tier 4 GD per match', float(d[d.club_tier == 4].gd_per_match.iloc[0]), -0.320)
mono = all(d.sort_values('club_tier').gd_per_match.diff().dropna() < 0)
P('   [%s] %-62s %s' % ('PASS' if mono else 'FAIL',
                        'discrimination: GD per match is monotone across the four tiers',
                        'monotone decreasing'))
if not mono:
    FAIL.append('monotonicity')

ds = pd.read_csv(os.path.join(OUT, 'x03_designs.csv'), encoding='utf-8-sig')
chk('design: hierarchical coverage',
    float(ds[ds.design.str.startswith('HIERARCHICAL')].coverage.iloc[0]), 0.8058)
chk('design: hierarchical vs GD',
    float(ds[ds.design.str.startswith('HIERARCHICAL')].vs_gd.iloc[0]), 0.4620)

P()
P('=' * 104)
if FAIL:
    P('X04 FAILED -- %d assertion(s) drifted: %s' % (len(FAIL), ', '.join(FAIL)))
else:
    P('X04 PASSED -- all %d headline assertions reproduce.' % (len(L) and sum(
        1 for x in L if x.strip().startswith('[PASS]'))))
P('=' * 104)
with open(os.path.join(OUT, 'x04_verify.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
sys.exit(1 if FAIL else 0)
