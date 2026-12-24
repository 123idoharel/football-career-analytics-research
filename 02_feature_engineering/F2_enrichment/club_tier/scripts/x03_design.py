# -*- coding: utf-8 -*-
"""
X03 -- EVALUATING CONCRETE CLUB-TIER DESIGNS.

WHAT IS INVESTIGATED AND WHY
  X02 established that prior squad market value is the single best out-of-sample predictor of a
  club's sporting output in the following season (0.424 attack / 0.453 goal difference), beating
  every sporting-output signal and every averaged composite tested -- but that its coverage falls
  to 0.62 at league tier 8 and that 19.1% of club-seasons carry no signal at all. This script
  turns that into a decision:

    3.1  Does a HIERARCHICAL fallback (value, else sporting output, else default) do better than
         value alone, or does it dilute it? Tested out-of-sample, not assumed.
    3.2  Competition STRUCTURE: group-based leagues and extreme club counts, which decide whether
         a single within-competition ranking is even meaningful.
    3.3  TIER BOUNDARIES: equal quartiles versus value-break boundaries, and what tier sizes each
         actually produces. Equal sizes are not imposed unless the evidence supports them.
    3.4  STABILITY: how often a club's tier changes between consecutive seasons. A tier that
         oscillates is measuring noise.
    3.5  DISCRIMINATION: do the resulting four tiers separate real sporting outcomes in season S?
    3.6  MULTI-CLUB PLAYER-SEASONS: how many, and what the approved player-season rules imply.
    3.7  REALISED COVERAGE per objective, which is what the proposal must promise.

  NOTHING IS IMPLEMENTED. No club tier is written to any dataset.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
CORE = os.path.join(STG, 'data', '_core')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'club_tier', 'evidence')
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


head('X03 -- EVALUATING CONCRETE CLUB-TIER DESIGNS')
X = pd.read_parquet(os.path.join(OUT, 'x02_signals.parquet'))
# the season-S outcome ranks are the validation targets; rebuilt here because x02 wrote the
# parquet before creating them.
X['t_attack'] = X.groupby(['comp', 'season']).gpm.rank(pct=True)
X['t_gd'] = X.groupby(['comp', 'season']).gdpm.rank(pct=True)

# ---------------------------------------------------------------- 3.1 hierarchical fallback
head('3.1 DOES A HIERARCHICAL FALLBACK BEAT VALUE ALONE?')
P('   Value is the best signal but the least complete. The question is whether filling its gaps')
P('   with a weaker signal helps (more club-seasons covered) or hurts (a worse ordering mixed')
P('   into the same scale). Both are measured on the SAME club-seasons wherever possible.')
P()
X['h_strength'] = X.r_value
X['h_source'] = np.where(X.r_value.notna(), 'value', None)
m = X.h_strength.isna() & X.r_attack.notna()
X.loc[m, 'h_strength'] = X.loc[m, 'r_attack']
X.loc[m, 'h_source'] = 'attack'
m2 = X.h_strength.isna() & X.r_pedigree.notna()
X.loc[m2, 'h_strength'] = X.loc[m2, 'r_pedigree']
X.loc[m2, 'h_source'] = 'pedigree'

P('   %-46s %10s %14s %14s' % ('design', 'coverage', 'vs ATTACK in S', 'vs GD in S'))
P('-' * 104)
rows = []
for nm, col in [('value only', 'r_value'), ('sporting output only (goals scored)', 'r_attack'),
                ('goal difference only (gated)', 'r_gd'),
                ('HIERARCHICAL value -> attack -> pedigree', 'h_strength')]:
    va, vg = [], []
    for _, g in X.groupby(['comp', 'season']):
        a, b = sp(g[col], g['t_attack']), sp(g[col], g['t_gd'])
        if not np.isnan(a):
            va.append(a)
        if not np.isnan(b):
            vg.append(b)
    P('   %-46s %10.4f %14.4f %14.4f'
      % (nm, X[col].notna().mean(), np.mean(va), np.mean(vg)))
    rows.append({'design': nm, 'coverage': float(X[col].notna().mean()),
                 'vs_attack': float(np.mean(va)), 'vs_gd': float(np.mean(vg))})
pd.DataFrame(rows).to_csv(os.path.join(OUT, 'x03_designs.csv'), index=False,
                          encoding='utf-8-sig')
P()
P('   Where the fallback fires, is it better than nothing? Measured ONLY on club-seasons that')
P('   have no value but do have a sporting signal:')
sub = X[X.r_value.isna() & X.r_attack.notna()]
va = []
for _, g in sub.groupby(['comp', 'season']):
    a = sp(g['r_attack'], g['t_attack'])
    if not np.isnan(a):
        va.append(a)
P('      club-seasons in this group   : %s' % format(len(sub), ',d'))
P('      fallback vs ATTACK in S      : %.4f over %d competition-seasons'
  % (np.mean(va) if va else np.nan, len(va)))
P()
P('   Composition of the hierarchical signal:')
vc = X.h_source.value_counts(dropna=False)
for k, n in vc.items():
    P('      %-12s %8s  (%.4f)' % (str(k), format(n, ',d'), n / len(X)))

# ---------------------------------------------------------------- 3.2 competition structure
head('3.2 COMPETITION STRUCTURE -- group leagues and extreme club counts')
sz = X.groupby(['comp', 'season']).club.nunique().rename('n').reset_index()
big = sz[sz.n >= 30].groupby('comp').agg(seasons=('season', 'size'), max_n=('n', 'max'),
                                         med_n=('n', 'median')).sort_values('max_n',
                                                                            ascending=False)
P('   Competitions ever exceeding 30 clubs in one season (candidate multi-group structures):')
P('   %-46s %9s %9s %9s' % ('competition', 'seasons', 'max clubs', 'median'))
for c, r in big.head(14).iterrows():
    P('   %-46s %9d %9d %9.0f' % (str(c)[:46], r.seasons, r.max_n, r.med_n))
P()
P('   total competition-seasons with >= 30 clubs : %d (%.4f)'
  % (int((sz.n >= 30).sum()), (sz.n >= 30).mean()))
P('   total competition-seasons with <= 10 clubs : %d (%.4f)'
  % (int((sz.n <= 10).sum()), (sz.n <= 10).mean()))
P()
P('   A competition with 30+ clubs is almost certainly played in GROUPS, so a single')
P('   within-competition ranking mixes clubs that never met. A competition with 6-10 clubs')
P('   cannot support four tiers of meaningful size. Both need an explicit rule.')

# ---------------------------------------------------------------- 3.3 tier boundaries
head('3.3 TIER BOUNDARIES -- equal quartiles versus value breaks')
P('   Two candidate rules, both applied within competition-season on the hierarchical strength:')
P('     RULE Q  -- equal quartiles: tier 1 = top 25%, 2 = next 25%, 3, 4.')
P('     RULE V  -- fixed value-share boundaries reflecting the measured concentration: tier 1 =')
P('                top 15%, tier 2 = next 25%, tier 3 = next 30%, tier 4 = bottom 30%.')
P('   RULE V is motivated by 2.7: the strongest clubs are far above the median (top/median 6.6 at')
P('   league tier 1), so an elite group narrower than a quartile is professionally more faithful.')
P()


def assign(g, cuts):
    r = g.h_strength.rank(pct=True, ascending=False)     # 0 = strongest
    out = pd.Series(np.nan, index=g.index)
    lo = 0.0
    for i, c in enumerate(cuts, start=1):
        out[(r > lo) & (r <= c)] = i
        lo = c
    return out


for nm, cuts in [('RULE Q (25/25/25/25)', [.25, .50, .75, 1.0]),
                 ('RULE V (15/25/30/30)', [.15, .40, .70, 1.0])]:
    X['ct_' + nm[5]] = X.groupby(['comp', 'season'], group_keys=False).apply(
        lambda g: assign(g, cuts))
for nm, col in [('RULE Q', 'ct_Q'), ('RULE V', 'ct_V')]:
    vc = X[col].value_counts(normalize=True).sort_index()
    P('   %-10s realised tier shares: %s'
      % (nm, '  '.join('T%d %.3f' % (int(k), v) for k, v in vc.items())))
P()
P('   Realised tier SIZES in clubs, by competition size (RULE V):')
P('   %-20s %9s %9s %9s %9s %9s' % ('league size', 'cells', 'T1', 'T2', 'T3', 'T4'))
for lab, lo, hi in [('6-11 clubs', 0, 11), ('12-15', 12, 15), ('16-20', 16, 20),
                    ('21-29', 21, 29), ('30+', 30, 999)]:
    k = sz[(sz.n >= lo) & (sz.n <= hi)][['comp', 'season']]
    g = X.merge(k, on=['comp', 'season'])
    if not len(g):
        continue
    cnt = g.groupby(['comp', 'season']).ct_V.value_counts().unstack().mean()
    P('   %-20s %9d %9.1f %9.1f %9.1f %9.1f'
      % (lab, len(k), cnt.get(1, np.nan), cnt.get(2, np.nan), cnt.get(3, np.nan),
         cnt.get(4, np.nan)))

# ---------------------------------------------------------------- 3.4 stability
head('3.4 STABILITY -- does a club keep its tier from season to season?')
X = X.sort_values(['club', 'season'])
for col in ['ct_Q', 'ct_V']:
    X['prev_' + col] = X.groupby('club')[col].shift(1)
X['prev_season_'] = X.groupby('club').season.shift(1)
cons = X[(X.prev_season_ == X.season - 1) & X.ct_V.notna() & X.prev_ct_V.notna()]
P('   consecutive pairs with both tiers assigned: %s' % format(len(cons), ',d'))
for col in ['ct_Q', 'ct_V']:
    c2 = X[(X.prev_season_ == X.season - 1) & X[col].notna() & X['prev_' + col].notna()]
    same = (c2[col] == c2['prev_' + col]).mean()
    one = ((c2[col] - c2['prev_' + col]).abs() <= 1).mean()
    P('   %-8s unchanged %.4f | within one tier %.4f | mean |change| %.4f'
      % (col, same, one, (c2[col] - c2['prev_' + col]).abs().mean()))
P()
P('   Transitions under RULE V (row = previous tier, column = current):')
tm = pd.crosstab(cons.prev_ct_V, cons.ct_V, normalize='index').round(3)
P(tm.to_string())

# ---------------------------------------------------------------- 3.5 discrimination
head('3.5 DO THE FOUR TIERS SEPARATE REAL OUTCOMES IN SEASON S?')
P('   The tier is built only from information before season S. If it is meaningful, clubs in')
P('   tier 1 should actually outperform tier 4 clubs DURING season S.')
P()
P('   %-10s %9s %14s %14s %14s %14s'
  % ('club tier', 'cells', 'goals/match', 'conceded/match', 'GD/match', 'attack rank'))
P('-' * 104)
dis = []
for t in [1, 2, 3, 4]:
    g = X[X.ct_V == t]
    P('   %-10d %9s %14.3f %14.3f %14.3f %14.4f'
      % (t, format(len(g), ',d'), g.gpm.mean(), g.cpm.mean(), g.gdpm.mean(), g.t_attack.mean()))
    dis.append({'club_tier': t, 'cells': len(g), 'goals_per_match': float(g.gpm.mean()),
                'conceded_per_match': float(g.cpm.mean()), 'gd_per_match': float(g.gdpm.mean()),
                'mean_attack_rank': float(g.t_attack.mean())})
pd.DataFrame(dis).to_csv(os.path.join(OUT, 'x03_discrimination.csv'), index=False,
                         encoding='utf-8-sig')
t1, t4 = X[X.ct_V == 1], X[X.ct_V == 4]
P()
P('   tier 1 versus tier 4 in season S: goal difference per match %.3f vs %.3f (gap %.3f)'
  % (t1.gdpm.mean(), t4.gdpm.mean(), t1.gdpm.mean() - t4.gdpm.mean()))
P('   monotone across all four tiers on GD per match: %s'
  % ('YES' if all(dis[i]['gd_per_match'] > dis[i + 1]['gd_per_match'] for i in range(3))
     else 'NO'))

# ---------------------------------------------------------------- 3.6 multi-club seasons
head('3.6 MULTI-CLUB PLAYER-SEASONS')
S6 = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                     columns=['pid', 'season', 'club', 'minutes', 'comp', 'in_scope',
                              'any_in_scope'])
n_clubs = S6.groupby(['pid', 'season']).club.nunique()
P('   player-seasons                      : %s' % format(len(n_clubs), ',d'))
P('   with more than one club             : %s  (%.4f)'
  % (format(int((n_clubs > 1).sum()), ',d'), (n_clubs > 1).mean()))
P('   with three or more clubs            : %s  (%.4f)'
  % (format(int((n_clubs > 2).sum()), ',d'), (n_clubs > 2).mean()))
P()
multi = S6[S6.set_index(['pid', 'season']).index.isin(n_clubs[n_clubs > 1].index)]
top = (multi.sort_values(['minutes'], ascending=False)
       .drop_duplicates(['pid', 'season'], keep='first'))
tot = multi.groupby(['pid', 'season']).minutes.sum().rename('tot')
top = top.merge(tot, on=['pid', 'season'])
top['share'] = top.minutes / top.tot.replace(0, np.nan)
P('   For multi-club player-seasons, the share of the season\'s minutes played at the')
P('   MOST-PLAYED club (the club the approved player-season rules already select):')
P('      q10 %.4f | q25 %.4f | median %.4f | q75 %.4f | q90 %.4f'
  % (top.share.quantile(.10), top.share.quantile(.25), top.share.median(),
     top.share.quantile(.75), top.share.quantile(.90)))
P('      share of cases where the most-played club holds >= 60%% of minutes: %.4f'
  % float((top.share >= 0.60).mean()))
P('      share where it holds >= 80%%: %.4f' % float((top.share >= 0.80).mean()))

# ---------------------------------------------------------------- 3.7 realised coverage
head('3.7 REALISED COVERAGE PER OBJECTIVE')
P('   What fraction of each objective\'s observations would actually receive a club tier? This is')
P('   the number the proposal must promise, and it is measured by joining the candidate tier onto')
P('   the real observation keys.')
P()
CT = X[['comp', 'season', 'club', 'ct_V', 'h_source']].dropna(subset=['ct_V'])
P('   club-season-competition cells with a tier: %s of %s  (%.4f)'
  % (format(len(CT), ',d'), format(len(X), ',d'), len(CT) / len(X)))
P()
ENR = os.path.join(STG, 'enriched', 'data')
CTv = X[['comp', 'season', 'club', 'ct_V', 'h_source']].dropna(subset=['ct_V'])
cs1 = CTv.drop_duplicates(['club', 'season'])[['club', 'season', 'ct_V']]

P('   PRIOR-SEASON reference (seasons <= S-1 only) -- valid at every cutoff in every objective:')
for fam in ['classification_A', 'classification_B', 'market_value']:
    tot_n, got, seas = 0, 0, []
    for pos in ['GK', 'DEF', 'MID', 'FWD']:
        f = os.path.join(ENR, fam, '%s_single.parquet' % pos)
        cols = list(pd.read_parquet(f).columns)
        # the observed-season key differs by family: classification_A carries cutoff_season,
        # classification_B identifies its single-season window by window_last, market_value
        # carries season outright.
        sc = ('season' if 'season' in cols
              else 'cutoff_season' if 'cutoff_season' in cols else 'window_last')
        d = pd.read_parquet(f, columns=['club', sc]).rename(columns={sc: 'season'})
        d['season'] = d.season.astype('int64')
        j = d.merge(cs1, on=['club', 'season'], how='left')
        tot_n += len(j)
        got += int(j.ct_V.notna().sum())
        seas += list(d.season.unique())
    P('      %-20s observations %8s, tier on %8s  (%.4f)   seasons %d-%d'
      % (fam, format(tot_n, ',d'), format(got, ',d'), got / tot_n, min(seas), max(seas)))

for pos in ['GK', 'DEF', 'MID', 'FWD']:
    f = os.path.join(ENR, 'destination_performance', '%s_single.parquet' % pos)
    d = pd.read_parquet(f, columns=['club_s', 'season_s', 'club_d', 'season_d'])
    for c in ['season_s', 'season_d']:
        d[c] = d[c].astype('int64')
    a = d.merge(cs1.rename(columns={'club': 'club_s', 'season': 'season_s', 'ct_V': 'ct_s'}),
                on=['club_s', 'season_s'], how='left')
    a = a.merge(cs1.rename(columns={'club': 'club_d', 'season': 'season_d', 'ct_V': 'ct_d'}),
                on=['club_d', 'season_d'], how='left')
    P('      destination/%-4s source %.4f | destination %.4f | BOTH %.4f  (n=%s)'
      % (pos, a.ct_s.notna().mean(), a.ct_d.notna().mean(),
         (a.ct_s.notna() & a.ct_d.notna()).mean(), format(len(a), ',d')))

head('3.8 A SECOND REFERENCE POINT -- the club\'s OWN season-start squad value')
P('   The prior-season reference is unusable where no prior season exists, which is exactly where')
P('   the classification objective lives (its observations sit in the earliest seasons, and 2015')
P('   has no prior at all). A club-season that is new to the universe still has its OWN')
P('   start-of-season squad valuation, dated at the season start.')
P()
P('   CUTOFF SAFETY of that second reference, stated precisely:')
P('     classification and market value -- cutoff is the season END, so a season-start valuation')
P('                                        precedes it. SAFE.')
P('     destination, SOURCE side        -- cutoff is the transfer, inside the source season, so')
P('                                        the source season start precedes it. SAFE.')
P('     destination, DESTINATION side   -- SAFE for a within-season transfer (same season, whose')
P('                                        start precedes the cutoff); UNSAFE for a between-season')
P('                                        transfer, whose destination season starts after it.')
P('   It is therefore offered as a SEPARATE, DATED reference, never merged into the prior-season')
P('   one, so each objective can select on its own cutoff.')
P()
own = X.groupby(['comp', 'season'])['sv_mean'].rank(pct=True)
X['r_value_own'] = own
X['h2'] = X.h_strength.where(X.h_strength.notna(), X.r_value_own)
va, vg = [], []
for _, g in X.groupby(['comp', 'season']):
    a2, b2 = sp(g['r_value_own'], g['t_attack']), sp(g['r_value_own'], g['t_gd'])
    if not np.isnan(a2):
        va.append(a2)
    if not np.isnan(b2):
        vg.append(b2)
P('   own season-start value: coverage %.4f | vs ATTACK in S %.4f | vs GD in S %.4f'
  % (X.r_value_own.notna().mean(), np.mean(va), np.mean(vg)))
P('   combined availability (prior OR own-season): %.4f' % X.h2.notna().mean())
P()
X['ct_V2'] = X.groupby(['comp', 'season'], group_keys=False).apply(
    lambda g: assign(g.assign(h_strength=g.h2), [.15, .40, .70, 1.0]))
CT2 = X[['comp', 'season', 'club', 'ct_V2']].dropna(subset=['ct_V2'])
cs2 = CT2.drop_duplicates(['club', 'season'])[['club', 'season', 'ct_V2']]
P('   WITH the second reference, realised coverage per objective:')
for fam in ['classification_A', 'classification_B', 'market_value']:
    tot_n, got = 0, 0
    for pos in ['GK', 'DEF', 'MID', 'FWD']:
        f = os.path.join(ENR, fam, '%s_single.parquet' % pos)
        cols = list(pd.read_parquet(f).columns)
        # the observed-season key differs by family: classification_A carries cutoff_season,
        # classification_B identifies its single-season window by window_last, market_value
        # carries season outright.
        sc = ('season' if 'season' in cols
              else 'cutoff_season' if 'cutoff_season' in cols else 'window_last')
        d = pd.read_parquet(f, columns=['club', sc]).rename(columns={sc: 'season'})
        d['season'] = d.season.astype('int64')
        j = d.merge(cs2, on=['club', 'season'], how='left')
        tot_n += len(j)
        got += int(j.ct_V2.notna().sum())
    P('      %-20s observations %8s, tier on %8s  (%.4f)'
      % (fam, format(tot_n, ',d'), format(got, ',d'), got / tot_n))
for pos in ['GK', 'DEF', 'MID', 'FWD']:
    f = os.path.join(ENR, 'destination_performance', '%s_single.parquet' % pos)
    d = pd.read_parquet(f, columns=['club_s', 'season_s', 'club_d', 'season_d'])
    for c in ['season_s', 'season_d']:
        d[c] = d[c].astype('int64')
    a = d.merge(cs2.rename(columns={'club': 'club_s', 'season': 'season_s', 'ct_V2': 'ct_s'}),
                on=['club_s', 'season_s'], how='left')
    a = a.merge(cs1.rename(columns={'club': 'club_d', 'season': 'season_d', 'ct_V': 'ct_d'}),
                on=['club_d', 'season_d'], how='left')
    P('      destination/%-4s source(own-ok) %.4f | destination(prior-only) %.4f | BOTH %.4f'
      % (pos, a.ct_s.notna().mean(), a.ct_d.notna().mean(),
         (a.ct_s.notna() & a.ct_d.notna()).mean()))

head('3.9 WOULD A MULTI-SEASON AVERAGE BE MORE STABLE AND MORE ACCURATE?')
P('   A single prior season is noisy (3.4: the tier is unchanged on only 0.47 of consecutive')
P('   pairs). Averaging the two prior seasons should stabilise it -- but only if it does not cost')
P('   accuracy or coverage. All three are measured.')
P()
# NOTE: this lag merge is keyed on (club, season) while the frame is keyed
# (comp, season, club), so it DUPLICATES the 220 club-seasons that span two competitions. It is
# run on a local copy so the saved frame stays clean; x04 redoes this comparison correctly and the
# proposal quotes x04's figures, not these.
Z = X
X = X.copy()
V = X[['club', 'season', 'comp', 'sv_mean']].copy()
for k in [1, 2, 3]:
    lag = V[['club', 'season', 'sv_mean']].copy()
    lag['season'] = lag.season + k
    X = X.merge(lag.rename(columns={'sv_mean': 'sv_lag%d' % k}), on=['club', 'season'],
                how='left')
X['sv_avg2'] = X[['sv_lag1', 'sv_lag2']].mean(axis=1)
X['sv_avg3'] = X[['sv_lag1', 'sv_lag2', 'sv_lag3']].mean(axis=1)
for nm, col in [('one prior season', 'sv_lag1'), ('mean of two prior seasons', 'sv_avg2'),
                ('mean of three prior seasons', 'sv_avg3')]:
    rk = X.groupby(['comp', 'season'])[col].rank(pct=True)
    X['_r'] = rk
    va, vg = [], []
    for _, g in X.groupby(['comp', 'season']):
        a2, b2 = sp(g['_r'], g['t_attack']), sp(g['_r'], g['t_gd'])
        if not np.isnan(a2):
            va.append(a2)
        if not np.isnan(b2):
            vg.append(b2)
    X['_ct'] = X.groupby(['comp', 'season'], group_keys=False).apply(
        lambda g: assign(g.assign(h_strength=g['_r']), [.15, .40, .70, 1.0]))
    X = X.sort_values(['club', 'season'])
    X['_pct'] = X.groupby('club')['_ct'].shift(1)
    X['_ps'] = X.groupby('club').season.shift(1)
    cc = X[(X._ps == X.season - 1) & X._ct.notna() & X._pct.notna()]
    P('   %-30s coverage %.4f | vs ATTACK %.4f | vs GD %.4f | tier unchanged %.4f'
      % (nm, rk.notna().mean(), np.mean(va), np.mean(vg),
         float((cc._ct == cc._pct).mean())))

P()
P('=' * 104)
P('END OF X03 -- measurement only; no club tier has been written to any dataset.')
P('=' * 104)
assert len(Z) == len(Z.drop_duplicates(['comp', 'season', 'club'])), 'saved frame inflated'
Z.to_parquet(os.path.join(OUT, 'x03_candidate_tiers.parquet'), index=False)
with open(os.path.join(OUT, 'x03_design.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
print('\nwritten: x03_design.txt')
