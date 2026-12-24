# -*- coding: utf-8 -*-
"""
X02 -- CANDIDATE CLUB-STRENGTH SIGNALS: COVERAGE, AGREEMENT AND VALIDATION.

WHAT IS INVESTIGATED AND WHY
  X01 established that the club-season universe is 21,496 cells over 131 competitions and 11
  seasons, that squad coverage is essentially complete, and that team goals ARE reconstructible --
  but that goalkeeper-derived fields are silently corrupt in some league-seasons (a keeper credited
  with 3,245 minutes, 36 matches, 3 shots faced and 0 goals conceded). This script therefore:

    2.1  builds a per-league-season VALIDITY GATE for the defensive fields, since they are
         non-null and wrong rather than missing;
    2.2  constructs every candidate club-strength signal STRICTLY from seasons <= S-1, which is
         what makes a club tier for season S valid at every objective's prediction cutoff;
    2.3  measures each signal's coverage, overall and by league tier;
    2.4  measures how far the signals AGREE -- if they disagree, no single one can be called
         "club strength" without justification;
    2.5  VALIDATES them out-of-sample: does a signal built from seasons <= S-1 predict the club's
         actual sporting output IN season S? This is the only honest test, because every signal
         is correlated with itself in-sample;
    2.6  tests the professional hypothesis that newly promoted clubs are weakest;
    2.7  examines league SIZE and the shape of within-league strength, to decide whether equal
         tier sizes are defensible.

  NOTHING IS IMPLEMENTED. No club tier is assigned to any dataset.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
CORE = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                    'feature_engineering', 'stage_01_data_construction', 'data', '_core')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'club_tier', 'evidence')
os.makedirs(OUT, exist_ok=True)
L = []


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


head('X02 -- CANDIDATE CLUB-STRENGTH SIGNALS')

S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'comp', 'tier', 'minutes', 'matches',
                              'pos_primary', 'mv_start_eur', 'Goals', 'Conceded goals',
                              'Shots against', 'Clean sheets'])
S1['is_gk'] = S1.pos_primary.astype(str).str.upper().str.startswith('GK')

# ---------------------------------------------------------------- 2.1 validity gate
head('2.1 A VALIDITY GATE FOR THE DEFENSIVE FIELDS')
P('   The defensive fields are NON-NULL AND WRONG in some league-seasons, so a null check cannot')
P('   protect against them. Two independent gates are tested at the COMPETITION-SEASON level:')
P('     GATE A (league identity) -- total goals scored must equal total goals conceded, since')
P('              every goal has both a scorer and a conceder. Pass if |conceded/scored - 1| <= 0.10.')
P('     GATE B (plausibility)    -- a goalkeeper faces far more than a handful of shots. Pass if')
P('              the median shots-against per goalkeeper MATCH is at least 2.0.')
P()
gk = S1[S1.is_gk & (S1.matches >= 5)].copy()
gk['sa_per_match'] = gk['Shots against'] / gk.matches.replace(0, np.nan)
gate = (S1.groupby(['comp', 'season'])
        .agg(scored=('Goals', 'sum'), conceded=('Conceded goals', 'sum'))
        .reset_index())
gate = gate.merge(gk.groupby(['comp', 'season']).sa_per_match.median().rename('sa_med'),
                  on=['comp', 'season'], how='left')
gate['ratio'] = gate.conceded / gate.scored.replace(0, np.nan)
gate['gate_a'] = ((gate.ratio - 1).abs() <= 0.10)
gate['gate_b'] = gate.sa_med >= 2.0
gate['def_valid'] = gate.gate_a & gate.gate_b
gate.to_csv(os.path.join(OUT, 'x02_def_gate.csv'), index=False, encoding='utf-8-sig')
P('   competition-seasons              : %s' % format(len(gate), ',d'))
P('   pass GATE A (league identity)    : %s  (%.4f)'
  % (format(int(gate.gate_a.sum()), ',d'), gate.gate_a.mean()))
P('   pass GATE B (shots plausibility) : %s  (%.4f)'
  % (format(int(gate.gate_b.sum()), ',d'), gate.gate_b.mean()))
P('   pass BOTH                        : %s  (%.4f)'
  % (format(int(gate.def_valid.sum()), ',d'), gate.def_valid.mean()))
P('   agreement between the two gates  : %.4f'
  % float((gate.gate_a == gate.gate_b).mean()))
P()
P('   The two gates are INDEPENDENT constructions and agree on %.1f%% of competition-seasons,'
  % (100 * (gate.gate_a == gate.gate_b).mean()))
P('   which is what makes the defect real rather than an artefact of one test.')
P()
P('   Share of competition-seasons passing both, by league tier:')
tt = S1.groupby(['comp', 'season']).tier.first().rename('tier').reset_index()
gt = gate.merge(tt, on=['comp', 'season'])
for t, g in gt.groupby('tier'):
    P('      tier %-4s %5d comp-seasons, %.4f valid' % (t, len(g), g.def_valid.mean()))

# ---------------------------------------------------------------- 2.2 build signals
head('2.2 CANDIDATE SIGNALS, BUILT STRICTLY FROM SEASONS <= S-1')
P('   A club tier for season S must be knowable before S begins, because the destination side of')
P('   a transfer observation is evaluated at a cutoff that can precede the destination season.')
P('   Every signal below is therefore computed on the club\'s season S-1 (or on seasons < S), and')
P('   carries the reference date "start of season S".')
P()

CS = (S1.groupby(['comp', 'season', 'club'])
      .agg(tier=('tier', 'first'), minutes=('minutes', 'sum'),
           max_matches=('matches', 'max'), players=('pid', 'nunique'),
           goals=('Goals', 'sum'), conceded=('Conceded goals', 'sum'))
      .reset_index())
mvw = (S1.assign(w=S1.minutes * S1.mv_start_eur.fillna(0),
                 wn=S1.minutes * S1.mv_start_eur.notna())
       .groupby(['comp', 'season', 'club'])
       .agg(wsum=('w', 'sum'), wn=('wn', 'sum'), mins=('minutes', 'sum')).reset_index())
mvw['sv_mean'] = mvw.wsum / mvw.wn.replace(0, np.nan)
mvw['sv_cover'] = mvw.wn / mvw.mins.replace(0, np.nan)
CS = CS.merge(mvw[['comp', 'season', 'club', 'sv_mean', 'sv_cover']],
              on=['comp', 'season', 'club'], how='left')
CS = CS.merge(gate[['comp', 'season', 'def_valid']], on=['comp', 'season'], how='left')
CS['gpm'] = CS.goals / CS.max_matches.replace(0, np.nan)
CS['cpm'] = np.where(CS.def_valid, CS.conceded / CS.max_matches.replace(0, np.nan), np.nan)
CS['gdpm'] = CS.gpm - CS.cpm

# squad pedigree: the median BEST league tier each player had reached before this season
best = (S1.sort_values(['pid', 'season'])
        .groupby(['pid', 'season']).tier.min().reset_index().rename(columns={'tier': 'bt'}))
best = best.sort_values(['pid', 'season'])
best['prior_best'] = (best.groupby('pid').bt.cummin().groupby(best.pid).shift(1))
PB = S1.merge(best[['pid', 'season', 'prior_best']], on=['pid', 'season'], how='left')
ped = (PB.assign(w=PB.minutes * PB.prior_best, wn=PB.minutes * PB.prior_best.notna())
       .groupby(['comp', 'season', 'club']).agg(pw=('w', 'sum'), pn=('wn', 'sum')).reset_index())
ped['pedigree'] = ped.pw / ped.pn.replace(0, np.nan)
CS = CS.merge(ped[['comp', 'season', 'club', 'pedigree']], on=['comp', 'season', 'club'],
              how='left')

# Lag by one season, keyed on the CLUB, because the competition changes on promotion and
# relegation and the tier must still see what the club did before.
#
# A club can play in TWO competitions in one season (587 club-seasons do), so the PRIOR season
# must first be collapsed to ONE record per (club, season). Collapsing on the key instead of
# merging straight off (comp, season, club) is what keeps the join from duplicating rows -- a
# naive merge inflates 21,711 cells to 22,078. The ratios are rebuilt from re-summed numerators
# rather than averaged, since averaging two ratios is not the ratio of the combined season.
CB = (S1.groupby(['club', 'season'])
      .agg(tier=('tier', 'min'), minutes=('minutes', 'sum'), max_matches=('matches', 'max'),
           players=('pid', 'nunique'), goals=('Goals', 'sum'), conceded=('Conceded goals', 'sum'))
      .reset_index())
CB = CB.merge(mvw.groupby(['club', 'season'])[['wsum', 'wn', 'mins']].sum().reset_index(),
              on=['club', 'season'], how='left')
CB['sv_mean'] = CB.wsum / CB.wn.replace(0, np.nan)
CB['sv_cover'] = CB.wn / CB.mins.replace(0, np.nan)
CB = CB.merge(ped.groupby(['club', 'season'])[['pw', 'pn']].sum().reset_index(),
              on=['club', 'season'], how='left')
CB['pedigree'] = CB.pw / CB.pn.replace(0, np.nan)
# the club's prior season counts as defensively valid only if EVERY competition it played in
# passed the gate, since the goals are summed across them.
CB = CB.merge(CS.groupby(['club', 'season']).def_valid.min().reset_index(),
              on=['club', 'season'], how='left')
CB['gpm'] = CB.goals / CB.max_matches.replace(0, np.nan)
CB['cpm'] = np.where(CB.def_valid.fillna(False), CB.conceded / CB.max_matches.replace(0, np.nan),
                     np.nan)
CB['gdpm'] = CB.gpm - CB.cpm
assert len(CB) == len(CB.drop_duplicates(['club', 'season'])), 'club-season key not unique'

CS = CS.sort_values(['club', 'season'])
PREV = CB.copy()
PREV['season'] = PREV.season + 1
PREV = PREV.rename(columns={c: 'p_' + c for c in
                            ['tier', 'sv_mean', 'sv_cover', 'gpm', 'cpm', 'gdpm',
                             'pedigree', 'players', 'minutes', 'max_matches', 'def_valid']})
X = CS.merge(PREV[['club', 'season'] + [c for c in PREV.columns if c.startswith('p_')]],
             on=['club', 'season'], how='left')
assert len(X) == len(CS), 'prior-season join inflated rows: %d -> %d' % (len(CS), len(X))
X['p_comp'] = np.nan
X['has_prev'] = X.p_tier.notna()
X['promoted'] = X.p_tier.notna() & (X.tier < X.p_tier)
X['relegated'] = X.p_tier.notna() & (X.tier > X.p_tier)
X['new_to_universe'] = ~X.has_prev


def wrank(df, col, by=('comp', 'season')):
    return df.groupby(list(by))[col].rank(pct=True)


for c, nm in [('p_sv_mean', 'r_value'), ('p_gpm', 'r_attack'), ('p_gdpm', 'r_gd'),
              ('p_pedigree', 'r_pedigree')]:
    asc = False if nm == 'r_pedigree' else True      # pedigree: lower tier number is better
    X[nm] = X.groupby(['comp', 'season'])[c].rank(pct=True, ascending=asc)
X['r_prev_league'] = X.groupby(['comp', 'season']).p_tier.rank(pct=True, ascending=False)
X.to_parquet(os.path.join(OUT, 'x02_signals.parquet'), index=False)

SIG = ['r_value', 'r_attack', 'r_gd', 'r_pedigree', 'r_prev_league']
NAMES = {'r_value': 'prior squad market value', 'r_attack': 'prior goals scored per match',
         'r_gd': 'prior goal difference per match (gated)',
         'r_pedigree': 'squad pedigree (prior best league tier)',
         'r_prev_league': 'prior league tier'}

# ---------------------------------------------------------------- 2.3 coverage
head('2.3 COVERAGE OF EACH SIGNAL')
P('   %-42s %10s %28s' % ('signal', 'coverage', 'coverage by league tier 1..8'))
P('-' * 104)
cov_rows = []
for s in SIG:
    byt = [X[X.tier == t][s].notna().mean() for t in range(1, 9)]
    P('   %-42s %10.4f %s' % (NAMES[s], X[s].notna().mean(),
                              ' '.join('%.2f' % v for v in byt)))
    cov_rows.append(dict(signal=s, name=NAMES[s], coverage=float(X[s].notna().mean()),
                         **{'tier_%d' % t: v for t, v in zip(range(1, 9), byt)}))
pd.DataFrame(cov_rows).to_csv(os.path.join(OUT, 'x02_coverage.csv'), index=False,
                              encoding='utf-8-sig')
P()
P('   club-seasons with at least one signal : %s  (%.4f)'
  % (format(int(X[SIG].notna().any(axis=1).sum()), ',d'), X[SIG].notna().any(axis=1).mean()))
P('   club-seasons with ALL five signals    : %s  (%.4f)'
  % (format(int(X[SIG].notna().all(axis=1).sum()), ',d'), X[SIG].notna().all(axis=1).mean()))
P('   club-seasons with NO signal           : %s  (%.4f)   <- these need an explicit rule'
  % (format(int((~X[SIG].notna().any(axis=1)).sum()), ',d'),
     (~X[SIG].notna().any(axis=1)).mean()))

# ---------------------------------------------------------------- 2.4 agreement
head('2.4 DO THE SIGNALS AGREE WITH EACH OTHER?')
P('   Spearman correlation between signals, computed WITHIN competition-season and then averaged')
P('   over competition-seasons with at least 8 clubs carrying both signals.')
P()
P('   %-24s %s' % ('', ' '.join('%10s' % s.replace('r_', '')[:10] for s in SIG)))
AG = np.full((len(SIG), len(SIG)), np.nan)
for i, a in enumerate(SIG):
    row = []
    for j, b in enumerate(SIG):
        if i == j:
            row.append('      1.000')
            AG[i, j] = 1.0
            continue
        vals = []
        for _, g in X.groupby(['comp', 'season']):
            v = sp(g[a], g[b])
            if not np.isnan(v):
                vals.append(v)
        AG[i, j] = float(np.mean(vals)) if vals else np.nan
        row.append('%11.3f' % AG[i, j])
    P('   %-24s %s' % (a.replace('r_', ''), ''.join(row)))
pd.DataFrame(AG, index=SIG, columns=SIG).to_csv(os.path.join(OUT, 'x02_agreement.csv'),
                                                encoding='utf-8-sig')

# ---------------------------------------------------------------- 2.5 out-of-sample validation
head('2.5 OUT-OF-SAMPLE VALIDATION -- does a prior-season signal predict season S itself?')
P('   Every signal correlates with itself in-sample, so the honest test is whether a signal built')
P('   from seasons <= S-1 orders clubs by what they actually DO in season S. The target is the')
P('   club\'s own within-league rank in season S on two outcomes it was not built from:')
P('      ATTACK  -- goals scored per match in season S')
P('      DEFENCE -- goal difference per match in season S (gated competition-seasons only)')
P()
X['t_attack'] = X.groupby(['comp', 'season']).gpm.rank(pct=True)
X['t_gd'] = X.groupby(['comp', 'season']).gdpm.rank(pct=True)
P('   %-42s %16s %16s %10s' % ('signal (built from <= S-1)', 'vs ATTACK in S',
                               'vs GD in S', 'n cells'))
P('-' * 104)
val = []
for s in SIG + ['combo_value_pedigree']:
    if s == 'combo_value_pedigree':
        X[s] = X[['r_value', 'r_pedigree']].mean(axis=1)
    va, vg = [], []
    for _, g in X.groupby(['comp', 'season']):
        a = sp(g[s], g['t_attack'])
        b = sp(g[s], g['t_gd'])
        if not np.isnan(a):
            va.append(a)
        if not np.isnan(b):
            vg.append(b)
    nm = NAMES.get(s, 'MEAN of value and pedigree ranks')
    P('   %-42s %16.4f %16.4f %10d'
      % (nm[:42], np.mean(va) if va else np.nan, np.mean(vg) if vg else np.nan, len(va)))
    val.append({'signal': s, 'name': nm, 'vs_attack': float(np.mean(va)) if va else np.nan,
                'vs_gd': float(np.mean(vg)) if vg else np.nan, 'n_comp_seasons': len(va)})
pd.DataFrame(val).to_csv(os.path.join(OUT, 'x02_validation.csv'), index=False,
                         encoding='utf-8-sig')

# ---------------------------------------------------------------- 2.6 promoted clubs
head('2.6 ARE NEWLY PROMOTED CLUBS THE WEAKEST?')
P('   A professional prior worth testing rather than assuming, because it is the natural rule for')
P('   a club with no usable prior-season signal in its new competition.')
P()
P('   %-24s %9s %14s %14s %14s'
  % ('group', 'cells', 'mean attack', 'mean GD rank', 'mean value rank'))
P('-' * 104)
for lab, m in [('promoted into S', X.promoted), ('relegated into S', X.relegated),
               ('continuing', X.has_prev & ~X.promoted & ~X.relegated),
               ('new to the universe', X.new_to_universe)]:
    g = X[m]
    P('   %-24s %9s %14.4f %14.4f %14.4f'
      % (lab, format(len(g), ',d'), g.t_attack.mean(), g.t_gd.mean(), g.r_value.mean()))
P()
P('   Within-league rank of promoted clubs in their FIRST season in the new competition')
P('   (0.0 = weakest in the league, 1.0 = strongest):')
pr = X[X.promoted]
for q in [0.10, 0.25, 0.50, 0.75, 0.90]:
    P('      quantile %.2f of attack rank: %.4f' % (q, pr.t_attack.quantile(q)))
P('      share finishing in the bottom third on attack: %.4f'
  % float((pr.t_attack <= 1 / 3).mean()))
P('      share finishing in the top third on attack   : %.4f'
  % float((pr.t_attack >= 2 / 3).mean()))

# ---------------------------------------------------------------- 2.7 league size and shape
head('2.7 LEAGUE SIZE AND THE SHAPE OF WITHIN-LEAGUE STRENGTH')
P('   Equal-sized tiers should not be imposed if the evidence does not support them.')
P()
sz = X.groupby(['comp', 'season']).club.nunique()
P('   clubs per competition-season: min %d | q25 %.0f | median %.0f | q75 %.0f | max %d'
  % (sz.min(), sz.quantile(.25), sz.median(), sz.quantile(.75), sz.max()))
P('   competition-seasons with fewer than 12 clubs: %d (%.4f)  <- four tiers mean <3 clubs each'
  % (int((sz < 12).sum()), (sz < 12).mean()))
P('   competition-seasons with fewer than 8 clubs : %d (%.4f)'
  % (int((sz < 8).sum()), (sz < 8).mean()))
P()
P('   Is within-league squad value CONCENTRATED or EVEN? Measured as the ratio of the top club\'s')
P('   squad value to the league median, and the share of total league value held by the top 2.')
conc = []
for (c, s), g in X.groupby(['comp', 'season']):
    v = g.p_sv_mean.dropna()
    if len(v) >= 8:
        conc.append({'comp': c, 'season': s, 'n': len(v),
                     'top_over_median': float(v.max() / v.median()) if v.median() else np.nan,
                     'top2_share': float(v.nlargest(2).sum() / v.sum()),
                     'tier': float(g.tier.iloc[0])})
CC = pd.DataFrame(conc)
CC.to_csv(os.path.join(OUT, 'x02_concentration.csv'), index=False, encoding='utf-8-sig')
P('   top club / league median squad value: q25 %.2f | median %.2f | q75 %.2f | q95 %.2f'
  % (CC.top_over_median.quantile(.25), CC.top_over_median.median(),
     CC.top_over_median.quantile(.75), CC.top_over_median.quantile(.95)))
P('   share of league squad value held by the top 2 clubs: median %.4f | q95 %.4f'
  % (CC.top2_share.median(), CC.top2_share.quantile(.95)))
P()
P('   by league tier:')
P('   %-6s %9s %18s %18s' % ('tier', 'cells', 'med top/median', 'med top-2 share'))
for t, g in CC.groupby('tier'):
    P('   %-6s %9d %18.2f %18.4f' % (t, len(g), g.top_over_median.median(), g.top2_share.median()))
P()
P('   The most concentrated competition-seasons (a few clubs far above the rest):')
for _, r in CC.nlargest(8, 'top_over_median').iterrows():
    P('      %-36s %4d  top/median %6.1f  top-2 share %.3f  (%d clubs)'
      % (str(r.comp)[:36], r.season, r.top_over_median, r.top2_share, r.n))

P()
P('=' * 104)
P('END OF X02 -- measurement only; no club tier has been assigned.')
P('=' * 104)
with open(os.path.join(OUT, 'x02_signals.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
print('\nwritten: x02_signals.txt')
