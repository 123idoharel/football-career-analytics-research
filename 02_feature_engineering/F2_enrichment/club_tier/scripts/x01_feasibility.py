# -*- coding: utf-8 -*-
"""
X01 -- CLUB TIER: WHAT INFORMATION ACTUALLY EXISTS?

WHAT IS INVESTIGATED AND WHY
  A club tier can only be as good as the club-level information behind it. A prior finding in this
  project states flatly that "no sporting results exist" -- no tables, points or goal differences.
  That finding was established on the LIVE serving layer. This script tests whether it also holds
  for the ACADEMIC Stage-1 layer, because `s09_spell_panel` carries ABSOLUTE season totals
  (Goals, Conceded goals, Clean sheets, xG, xG against) alongside a club key, which would make
  team-level results reconstructible by aggregation.

  The questions, in the order that decides the methodology:
    1.1  What is the club-season universe -- how many clubs, seasons, competitions?
    1.2  Is squad coverage COMPLETE enough to aggregate? A club-season is only usable if the
         panel holds most of the minutes actually played. Measured against the identity
         11 players x 90 minutes x matches.
    1.3  Can team GOALS SCORED and GOALS CONCEDED be reconstructed, and do they behave like
         real team results (goals scored by one side = goals conceded by opponents)?
    1.4  What squad MARKET VALUE coverage exists per club-season?
    1.5  Are promotion and relegation observable?

  NOTHING IS IMPLEMENTED. No club tier is assigned anywhere.

Run from the repository root:  python -X utf8 -I <this file>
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
os.makedirs(OUT, exist_ok=True)

L = []


def P(s=''):
    print(s)
    L.append(s)


def rule(c='='):
    P(c * 104)


def head(s):
    P()
    rule()
    P(s)
    rule()


head('X01 -- CLUB TIER FEASIBILITY: WHAT CLUB-LEVEL INFORMATION EXISTS?')

SP = pd.read_parquet(os.path.join(CORE, 's09_spell_panel.parquet'),
                     columns=['pid', 'season', 'club', 'minutes', 'matches', 'n_comps',
                              'Goals', 'Conceded goals', 'Clean sheets', 'Shots against',
                              'xG', 'xG against'])
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'comp', 'tier', 'fmt', 'minutes',
                              'matches', 'season_start', 'season_end', 'src_file',
                              'mv_start_eur', 'mv_end_eur', 'pos_primary', 'age'])

# ---------------------------------------------------------------- 1.1 the universe
head('1.1 THE CLUB-SEASON UNIVERSE')
S1['cs'] = S1.club.astype(str) + '|' + S1.season.astype(str) + '|' + S1.comp.astype(str)
P('   spell rows                      : %s' % format(len(S1), ',d'))
P('   distinct competitions           : %s' % format(S1.comp.nunique(), ',d'))
P('   distinct seasons                : %s  (%d - %d)'
  % (S1.season.nunique(), S1.season.min(), S1.season.max()))
P('   distinct clubs (raw label)      : %s' % format(S1.club.nunique(), ',d'))
P('   distinct club-season-competition: %s' % format(S1.cs.nunique(), ',d'))
P('   distinct club-season            : %s'
  % format((S1.club.astype(str) + '|' + S1.season.astype(str)).nunique(), ',d'))
P()
bys = S1.groupby('season').agg(clubs=('club', 'nunique'), comps=('comp', 'nunique'),
                               rows=('pid', 'size'))
P('   %-8s %10s %10s %12s' % ('season', 'clubs', 'comps', 'spell rows'))
for s, r in bys.iterrows():
    P('   %-8d %10s %10d %12s' % (s, format(r.clubs, ',d'), r.comps, format(r.rows, ',d')))
P()
bt = S1.groupby('tier').agg(clubs=('club', 'nunique'), comps=('comp', 'nunique'))
P('   clubs and competitions by LEAGUE TIER:')
for t, r in bt.iterrows():
    P('      tier %-4s %6s clubs across %3d competitions' % (t, format(r.clubs, ',d'), r.comps))

# ---------------------------------------------------------------- 1.2 squad coverage
head('1.2 IS SQUAD COVERAGE COMPLETE ENOUGH TO AGGREGATE?')
P('   A club-season is usable for team-level aggregation only if the panel holds most of the')
P('   minutes actually played. A complete league campaign satisfies the identity')
P('        total outfield+GK minutes  =  11 players x 90 minutes x matches played.')
P('   "matches" here is the MAXIMUM matches recorded for any player of that club-season, which is')
P('   a lower bound on the fixtures played. coverage = observed minutes / (11 x 90 x matches).')
P()
g = (S1.groupby(['comp', 'season', 'club'])
     .agg(players=('pid', 'nunique'), minutes=('minutes', 'sum'),
          max_matches=('matches', 'max'), tier=('tier', 'first'),
          fmt=('fmt', 'first'))
     .reset_index())
g['expected'] = 11 * 90 * g.max_matches
g['coverage'] = np.where(g.expected > 0, g.minutes / g.expected, np.nan)
g.to_parquet(os.path.join(OUT, 'x01_club_seasons.parquet'), index=False)

P('   club-season-competition cells   : %s' % format(len(g), ',d'))
P('   median squad size in the panel  : %.0f players' % g.players.median())
P('   median max matches              : %.0f' % g.max_matches.median())
P()
P('   %-10s %9s %9s %9s %9s %9s %9s'
  % ('quantile', '0.05', '0.25', 'median', '0.75', '0.95', 'mean'))
q = g.coverage.quantile([.05, .25, .5, .75, .95])
P('   %-10s %9.4f %9.4f %9.4f %9.4f %9.4f %9.4f'
  % ('coverage', q[.05], q[.25], q[.5], q[.75], q[.95], g.coverage.mean()))
qq = g.players.quantile([.05, .25, .5, .75, .95])
P('   %-10s %9.0f %9.0f %9.0f %9.0f %9.0f %9.0f'
  % ('players', qq[.05], qq[.25], qq[.5], qq[.75], qq[.95], g.players.mean()))
P()
for thr in [0.50, 0.70, 0.80, 0.90, 0.95]:
    P('   club-seasons with coverage >= %.2f : %7s  (%.4f)'
      % (thr, format(int((g.coverage >= thr).sum()), ',d'), (g.coverage >= thr).mean()))
P()
P('   coverage by LEAGUE TIER (this decides whether the tier can be built uniformly):')
P('   %-6s %10s %10s %10s %10s %12s'
  % ('tier', 'cells', 'med cover', 'med players', '>=0.80', 'med matches'))
bycov = []
for t, gg in g.groupby('tier'):
    P('   %-6s %10s %10.4f %10.0f %10.4f %12.0f'
      % (t, format(len(gg), ',d'), gg.coverage.median(), gg.players.median(),
         (gg.coverage >= 0.80).mean(), gg.max_matches.median()))
    bycov.append({'tier': t, 'cells': len(gg), 'median_coverage': gg.coverage.median(),
                  'median_players': gg.players.median(),
                  'share_cover_80': float((gg.coverage >= 0.80).mean())})
pd.DataFrame(bycov).to_csv(os.path.join(OUT, 'x01_coverage_by_tier.csv'), index=False,
                           encoding='utf-8-sig')

# ---------------------------------------------------------------- 1.3 team results
head('1.3 CAN TEAM GOALS SCORED AND CONCEDED BE RECONSTRUCTED?')
P('   The spell panel carries ABSOLUTE season totals per player. Summing them over a club-season')
P('   should reproduce team goals scored; summing goalkeepers\' conceded goals should reproduce')
P('   team goals conceded. The test of whether these are REAL team results is the league identity:')
P('   within one competition-season, total goals SCORED must equal total goals CONCEDED.')
P()
SPC = SP.merge(S1[['pid', 'season', 'club', 'comp', 'tier']].drop_duplicates(
    ['pid', 'season', 'club']), on=['pid', 'season', 'club'], how='inner')
t = (SPC.groupby(['comp', 'season'])
     .agg(goals=('Goals', 'sum'), conceded=('Conceded goals', 'sum'),
          clean=('Clean sheets', 'sum'), xg=('xG', 'sum'), xga=('xG against', 'sum'),
          clubs=('club', 'nunique'))
     .reset_index())
t['ratio'] = t.conceded / t.goals.replace(0, np.nan)
t.to_csv(os.path.join(OUT, 'x01_league_identity.csv'), index=False, encoding='utf-8-sig')
P('   competition-seasons tested      : %s' % format(len(t), ',d'))
P('   ratio conceded/scored -- if team results are complete this is ~1.00')
qr = t.ratio.quantile([.05, .25, .5, .75, .95])
P('      q05 %.4f | q25 %.4f | MEDIAN %.4f | q75 %.4f | q95 %.4f'
  % (qr[.05], qr[.25], qr[.5], qr[.75], qr[.95]))
P('      within 10%% of parity        : %.4f of competition-seasons'
  % float(((t.ratio - 1).abs() <= 0.10).mean()))
P('      within 20%% of parity        : %.4f' % float(((t.ratio - 1).abs() <= 0.20).mean()))
P()
P('   Worst and best competition-seasons by |ratio - 1|:')
t2 = t.dropna(subset=['ratio']).copy()
t2['dev'] = (t2.ratio - 1).abs()
for lab, sub in [('BEST ', t2.nsmallest(5, 'dev')), ('WORST', t2.nlargest(5, 'dev'))]:
    for _, r in sub.iterrows():
        P('      %s %-34s %4d  scored %7s conceded %7s ratio %.3f (clubs %d)'
          % (lab, str(r.comp)[:34], r.season, format(int(r.goals), ',d'),
             format(int(r.conceded), ',d'), r.ratio, r.clubs))

# ---------------------------------------------------------------- 1.4 squad market value
head('1.4 SQUAD MARKET VALUE COVERAGE PER CLUB-SEASON')
P('   Squad value is the component the prior club-strength work found most defensible, but it was')
P('   also the one with the worst coverage (0.7369 on the LIVE population). Measured here as the')
P('   share of each club-season\'s PANEL MINUTES contributed by players carrying a start-of-season')
P('   valuation -- minutes-weighted, because a value present only on fringe players is not a')
P('   usable squad value.')
P()
S1['mv_ok'] = S1.mv_start_eur.notna() & (S1.mv_start_eur > 0)
mv = (S1.assign(mw=S1.minutes * S1.mv_ok)
      .groupby(['comp', 'season', 'club'])
      .agg(minutes=('minutes', 'sum'), mw=('mw', 'sum'), n=('pid', 'nunique'),
           n_mv=('mv_ok', 'sum'), tier=('tier', 'first'))
      .reset_index())
mv['mv_minute_cover'] = np.where(mv.minutes > 0, mv.mw / mv.minutes, np.nan)
mv['mv_player_cover'] = mv.n_mv / mv.n
mv.to_csv(os.path.join(OUT, 'x01_mv_coverage.csv'), index=False, encoding='utf-8-sig')
qm = mv.mv_minute_cover.quantile([.05, .25, .5, .75, .95])
P('   minutes-weighted valuation coverage per club-season:')
P('      q05 %.4f | q25 %.4f | MEDIAN %.4f | q75 %.4f | q95 %.4f'
  % (qm[.05], qm[.25], qm[.5], qm[.75], qm[.95]))
P()
P('   %-6s %10s %14s %14s %12s'
  % ('tier', 'cells', 'med mv cover', 'share >= 0.70', 'share >= 0.50'))
for ti, gg in mv.groupby('tier'):
    P('   %-6s %10s %14.4f %14.4f %12.4f'
      % (ti, format(len(gg), ',d'), gg.mv_minute_cover.median(),
         (gg.mv_minute_cover >= 0.70).mean(), (gg.mv_minute_cover >= 0.50).mean()))

# ---------------------------------------------------------------- 1.5 promotion / relegation
head('1.5 ARE PROMOTION AND RELEGATION OBSERVABLE?')
P('   A club that changes competition between consecutive seasons has been promoted, relegated or')
P('   has moved country. This is observable WITHOUT sporting results, from the competition and')
P('   league tier the club appears in each season.')
P()
cs = (S1.groupby(['club', 'season'])
      .agg(tier=('tier', 'min'), comp=('comp', 'first'), minutes=('minutes', 'sum'))
      .reset_index().sort_values(['club', 'season']))
cs['prev_tier'] = cs.groupby('club').tier.shift(1)
cs['prev_comp'] = cs.groupby('club').comp.shift(1)
cs['prev_season'] = cs.groupby('club').season.shift(1)
cons = cs[cs.prev_season == cs.season - 1].copy()
cons['moved'] = cons.comp != cons.prev_comp
cons['d_tier'] = cons.tier - cons.prev_tier
P('   consecutive club-season pairs   : %s' % format(len(cons), ',d'))
P('   changed competition             : %s  (%.4f)'
  % (format(int(cons.moved.sum()), ',d'), cons.moved.mean()))
P('   moved UP a league tier (promoted): %s  (%.4f)'
  % (format(int((cons.d_tier < 0).sum()), ',d'), (cons.d_tier < 0).mean()))
P('   moved DOWN a league tier (relegated): %s  (%.4f)'
  % (format(int((cons.d_tier > 0).sum()), ',d'), (cons.d_tier > 0).mean()))
P('   same tier, different competition : %s  (%.4f)'
  % (format(int(((cons.d_tier == 0) & cons.moved).sum()), ',d'),
     ((cons.d_tier == 0) & cons.moved).mean()))
cons.to_csv(os.path.join(OUT, 'x01_tier_moves.csv'), index=False, encoding='utf-8-sig')
P()
P('   How many club-seasons have a PRIOR season observed at all? (this bounds any method that')
P('   uses only pre-season information, which is what cutoff-safety requires)')
has_prev = cs.prev_season.notna() & (cs.prev_season == cs.season - 1)
P('      club-seasons                 : %s' % format(len(cs), ',d'))
P('      with an immediately prior season observed: %s  (%.4f)'
  % (format(int(has_prev.sum()), ',d'), has_prev.mean()))
for s, gg in cs.groupby('season'):
    hp = (gg.prev_season.notna() & (gg.prev_season == gg.season - 1))
    P('         season %d: %6s club-seasons, %.4f have the prior season'
      % (s, format(len(gg), ',d'), hp.mean()))

rule()
P('END OF X01 -- no club tier has been assigned; this is a feasibility measurement only.')
rule()
with open(os.path.join(OUT, 'x01_feasibility.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
print('\nwritten: x01_feasibility.txt')
