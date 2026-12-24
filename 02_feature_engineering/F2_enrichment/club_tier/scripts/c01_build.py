# -*- coding: utf-8 -*-
"""
C01 -- BUILD THE STANDALONE CLUB TIER RESOURCE.

Produces ONE authoritative club_tier (1-4, strongest to weakest) per (club, season, competition),
for all 131 approved competitions, as a standalone table. It is NOT attached to any shared dataset
and no input specification is modified.

METHOD (see CLUB_TIER_METHODOLOGY.md for the full justification)

  1. SEASON ESTIMATES, per (club, season), pooled over every competition the club played that
     season:
       squad value  = minutes-weighted mean of player valuations; sv_cover = the minutes-weighted
                      share of squad minutes carrying a valuation
       goal diff    = (goals scored - goals conceded) / max matches, ONLY where the
                      competition-season passes the defensive validity gate, because the
                      goalkeeper-derived fields are non-null and WRONG in 13.7% of them
  2. ADJACENT-SEASON AVERAGING. Club strength is persistent, so each estimate is averaged over a
     window centred on S: {S-1, S, S+1} first, widening symmetrically to +/-2, +/-3 ... only when
     the narrower window yields nothing. Subsequent seasons are used deliberately: Club Tier is a
     contextual classification of standing, not a point-in-time forecast.
     A season enters the value window only if its own sv_cover >= CLUB_COVER_MIN.
  3. MEASURE CHOICE, per COMPETITION-SEASON, never per club -- monetary values and goal
     differences are never mixed inside one ranking:
       value            if the window-averaged league valuation coverage >= LEAGUE_COVER_MIN
       goal difference  else, if the competition-season's defensive fields are gate-valid
       no tier          otherwise (never fabricated)
  4. RANKING within competition-season on the chosen measure, strongest first, cut at 15/25/30/30.
     A competition-season needs at least MIN_CLUBS ranked clubs, since four tiers over fewer
     clubs is not a meaningful classification.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
ROOT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                    'feature_engineering', 'club_tier')
CORE = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                    'feature_engineering', 'stage_01_data_construction', 'data', '_core')
REF = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'professional_level',
                   'HANDOVER_SAGI', 'reference', 'leagues.csv')
DATA = os.path.join(ROOT, 'data')
OUT = os.path.join(ROOT, 'evidence')
os.makedirs(DATA, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- calibrated parameters (C00)
CLUB_COVER_MIN = 0.50     # a club-season's own valuation coverage; rank shift plateaus here
LEAGUE_COVER_MIN = 0.50   # window-averaged league coverage; value persistence 0.61-0.81 above,
#                           against goal difference's 0.30-0.56
LEAGUE_COVER_CROSSOVER = 0.25   # where value first out-persists goal difference (C00 section C);
#                           used only when the goal-difference fallback is unavailable
SHARE_MIN = 0.70          # a measure must cover most of a league before it may rank it
MAX_RADIUS = 3            # how far the adjacent-season search may widen
MIN_CLUBS = 8             # four tiers below this is not a meaningful classification
CUTS = (0.15, 0.40, 0.70, 1.00)
GATE_RATIO_TOL = 0.10
GATE_SHOTS_MIN = 2.0

L = []


def P(s=''):
    print(s)
    L.append(s)


def head(s):
    P()
    P('=' * 104)
    P(s)
    P('=' * 104)


head('C01 -- BUILDING THE STANDALONE CLUB TIER RESOURCE')
P('   parameters: CLUB_COVER_MIN=%.2f  LEAGUE_COVER_MIN=%.2f  CROSSOVER=%.2f'
  % (CLUB_COVER_MIN, LEAGUE_COVER_MIN, LEAGUE_COVER_CROSSOVER))
P('               SHARE_MIN=%.2f  MAX_RADIUS=%d  MIN_CLUBS=%d'
  % (SHARE_MIN, MAX_RADIUS, MIN_CLUBS))
P('   tier boundaries: %s' % ' / '.join('%.0f%%' % (c * 100) for c in CUTS))

S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'comp', 'tier', 'minutes', 'matches',
                              'pos_primary', 'mv_start_eur', 'Goals', 'Conceded goals',
                              'Shots against'])
S1['is_gk'] = S1.pos_primary.astype(str).str.upper().str.startswith('GK')
P()
P('   source: s01_spells -- %s rows, %d competitions, seasons %d-%d'
  % (format(len(S1), ',d'), S1.comp.nunique(), S1.season.min(), S1.season.max()))

# Competition -> country, for club identity (C04). The reference spells one country two ways:
# "China" (Chinese Super League) and "China PR" (China League One); left unnormalised the country
# filter would reject a legitimate move between those two Chinese divisions.
COUNTRY_ALIASES = {'China PR': 'China'}
LG = pd.read_csv(REF, encoding='utf-8-sig').rename(columns={'competition': 'comp'})
LG['country'] = LG.country.replace(COUNTRY_ALIASES)
COUNTRY = LG.set_index('comp').country
assert set(S1.comp.unique()) <= set(COUNTRY.index), 'a competition has no country'
P('   competition -> country: %d competitions, %d countries (league tier agrees 131/131)'
  % (len(COUNTRY), COUNTRY.nunique()))

# ---------------------------------------------------------------- 1. the defensive validity gate
head('1. DEFENSIVE VALIDITY GATE (per competition-season)')
gk = S1[S1.is_gk & (S1.matches >= 5)].copy()
gk['sa_per_match'] = gk['Shots against'] / gk.matches.replace(0, np.nan)
GATE = (S1.groupby(['comp', 'season'])
        .agg(league_scored=('Goals', 'sum'), league_conceded=('Conceded goals', 'sum')).reset_index()
        .merge(gk.groupby(['comp', 'season']).sa_per_match.median().rename('sa_med'),
               on=['comp', 'season'], how='left'))
GATE['identity_ratio'] = GATE.league_conceded / GATE.league_scored.replace(0, np.nan)
GATE['gate_identity'] = (GATE.identity_ratio - 1).abs() <= GATE_RATIO_TOL
GATE['gate_shots'] = GATE.sa_med >= GATE_SHOTS_MIN
GATE['def_valid'] = GATE.gate_identity & GATE.gate_shots
P('   competition-seasons        : %s' % format(len(GATE), ',d'))
P('   pass the identity gate     : %s (%.4f)'
  % (format(int(GATE.gate_identity.sum()), ',d'), GATE.gate_identity.mean()))
P('   pass the plausibility gate : %s (%.4f)'
  % (format(int(GATE.gate_shots.sum()), ',d'), GATE.gate_shots.mean()))
P('   pass BOTH -> usable GD     : %s (%.4f)'
  % (format(int(GATE.def_valid.sum()), ',d'), GATE.def_valid.mean()))

# ---------------------------------------------------------------- 2. cells and season estimates
head('2. CELLS AND PER-SEASON ESTIMATES')
CELL = (S1.groupby(['comp', 'season', 'club'])
        .agg(tier=('tier', 'first'), minutes=('minutes', 'sum'),
             max_matches=('matches', 'max'), squad_players=('pid', 'nunique')).reset_index())
assert len(CELL) == len(CELL.drop_duplicates(['comp', 'season', 'club'])), 'cell key not unique'
P('   club-season-competition cells : %s' % format(len(CELL), ',d'))

# Per (club, season, COMPETITION). Pooling a club-season across competitions is WRONG here,
# because club display names collide across countries: "Liverpool" is both Liverpool FC and
# Liverpool FC Montevideo, "Arsenal" is both Arsenal FC and Arsenal de Sarandi. Pooling dragged
# Liverpool's 2023 Premier League squad value from 42.2M to 22.8M and placed it in tier 3.
# 206 club-seasons (0.96%) span more than one competition and 200 of them span different league
# tiers, which is what makes the tier-proximity rule in step 3 able to separate them.
sv = (S1.assign(w=S1.minutes * S1.mv_start_eur.fillna(0),
                wn=S1.minutes * S1.mv_start_eur.notna())
      .groupby(['club', 'season', 'comp'])
      .agg(wsum=('w', 'sum'), wn=('wn', 'sum'), mins=('minutes', 'sum')).reset_index())
sv['sv_season'] = sv.wsum / sv.wn.replace(0, np.nan)
sv['sv_cover'] = sv.wn / sv.mins.replace(0, np.nan)
sv['sv_eligible'] = sv.sv_season.notna() & (sv.sv_cover >= CLUB_COVER_MIN)

gd = (S1.merge(GATE[['comp', 'season', 'def_valid']], on=['comp', 'season'], how='left')
      .groupby(['club', 'season', 'comp'])
      .agg(goals=('Goals', 'sum'), conceded=('Conceded goals', 'sum'),
           max_matches=('matches', 'max'), valid=('def_valid', 'min')).reset_index())
gd['gd_season'] = np.where(gd.valid.fillna(False),
                           (gd.goals - gd.conceded) / gd.max_matches.replace(0, np.nan), np.nan)
# Goals SCORED needs no gate: the outfield Goals field is non-null on 100% of spells in all 1,287
# competition-seasons, and it is the only strength signal that survives where the goalkeeper-derived
# conceded figures are corrupt. It is the last-resort measure.
gd['gs_season'] = gd.goals / gd.max_matches.replace(0, np.nan)
SEAS = (sv[['club', 'season', 'comp', 'sv_season', 'sv_cover', 'sv_eligible']]
        .merge(gd[['club', 'season', 'comp', 'gd_season', 'gs_season']],
               on=['club', 'season', 'comp'], how='outer')
        .merge(CELL[['club', 'season', 'comp', 'tier', 'minutes']],
               on=['club', 'season', 'comp'], how='left'))
assert len(SEAS) == len(SEAS.drop_duplicates(['club', 'season', 'comp'])), 'key not unique'
P('   club-season-competition estimates : %s' % format(len(SEAS), ',d'))
P('   with an eligible squad value      : %s (%.4f)'
  % (format(int(SEAS.sv_eligible.sum()), ',d'), SEAS.sv_eligible.mean()))
P('   with a gate-valid goal difference : %s (%.4f)'
  % (format(int(SEAS.gd_season.notna().sum()), ',d'), SEAS.gd_season.notna().mean()))
P('   with goals scored (ungated)       : %s (%.4f)'
  % (format(int(SEAS.gs_season.notna().sum()), ',d'), SEAS.gs_season.notna().mean()))

# ---------------------------------------------------------------- 3. adjacent-season averaging
head('3. ADJACENT-SEASON AVERAGING')
P('   Window {S-1, S, S+1}, widening to +/-2 then +/-3 only when the narrower window is empty.')
P('   Subsequent seasons are used deliberately: the tier describes standing, not a forecast.')
P()
P('   Within each adjacent season the club may appear in more than one competition -- either')
P('   legitimately, or because another country has a club of the same name. Identity is resolved')
P('   in two steps: a HARD COUNTRY FILTER rejects any candidate outside the target cell country,')
P('   then among the survivors the candidate whose LEAGUE TIER is closest to the target is taken,')
P('   with total minutes breaking ties -- following the club through promotion and relegation')
P('   inside its own pyramid.')
P()

CELL = CELL.sort_values(['comp', 'season', 'club']).reset_index(drop=True)
CELL['_id'] = np.arange(len(CELL))

SEAS['country'] = SEAS.comp.map(COUNTRY)
CELL['country'] = CELL.comp.map(COUNTRY)
CAND = SEAS.rename(columns={'season': 'c_season', 'comp': 'c_comp', 'tier': 'c_tier',
                            'minutes': 'c_minutes', 'country': 'c_country'})
J = CELL[['_id', 'club', 'season', 'tier', 'country']].merge(CAND, on='club', how='inner')
J['dt'] = (J.c_season - J.season).abs()
J = J[J.dt <= MAX_RADIUS].copy()
# HARD IDENTITY FILTER: a candidate is the same real club only if it is in the same country.
# 59 club display names appear in more than one country (666 cells); for 6 of them two countries
# sit at the SAME league tier, where tier proximity alone would choose arbitrarily, and 174
# candidate pairs inside the window are same-tier across countries. See c04_identity.txt.
n_before = len(J)
J = J[J.country == J.c_country].copy()
P('   candidate pairs rejected by the country filter : %s of %s'
  % (format(n_before - len(J), ',d'), format(n_before, ',d')))
J['dtier'] = (J.c_tier - J.tier).abs().fillna(99)
# one candidate per (target cell, candidate season): the tier-closest competition
J = J.sort_values(['_id', 'c_season', 'dtier', 'c_minutes'],
                  ascending=[True, True, True, False])
J = J.drop_duplicates(['_id', 'c_season'])
P('   candidate rows after tier-proximity selection : %s' % format(len(J), ',d'))


def window_pick(flag_col, value_col):
    """Smallest symmetric window around S holding any usable value; mean over that window."""
    u = J[J[flag_col]] if flag_col else J[J[value_col].notna()]
    rad = u.groupby('_id').dt.min().clip(lower=1).rename('r')
    w = u.merge(rad, on='_id')
    w = w[w.dt <= w.r]
    agg = w.groupby('_id').agg(val=(value_col, 'mean'), n=(value_col, 'size'),
                               r=('r', 'first'))
    return (CELL._id.map(agg.val), CELL._id.map(agg.n).fillna(0).astype(int),
            CELL._id.map(agg.r))


CELL['_sv_strict'], CELL['_nv'], CELL['_rv'] = window_pick('sv_eligible', 'sv_season')
# Second pass WITHOUT the per-club coverage floor. A club whose valuations are thin still has a
# real squad value on the same monetary scale, so using it is a documented relaxation rather than
# a fabricated classification.
J['_anyv'] = J.sv_season.notna()
CELL['_sv_relaxed'], _, _ = window_pick('_anyv', 'sv_season')
CELL['squad_value_eur'] = CELL._sv_strict.where(CELL._sv_strict.notna(), CELL._sv_relaxed)
CELL['_value_low_cov'] = CELL._sv_strict.isna() & CELL._sv_relaxed.notna()
J['_anyg'] = J.gd_season.notna()
CELL['gd_per_match'], CELL['_ng'], CELL['_rg'] = window_pick('_anyg', 'gd_season')
J['_anys'] = J.gs_season.notna()
CELL['gs_per_match'], _, _ = window_pick('_anys', 'gs_season')
P()
P('   cells on a floor-passing value estimate : %s (%.4f)'
  % (format(int(CELL._sv_strict.notna().sum()), ',d'), CELL._sv_strict.notna().mean()))
P('   cells needing the relaxed-coverage value: %s (%.4f)'
  % (format(int(CELL._value_low_cov.sum()), ',d'), CELL._value_low_cov.mean()))
P('   cells with a windowed squad value       : %s (%.4f)'
  % (format(int(CELL.squad_value_eur.notna().sum()), ',d'), CELL.squad_value_eur.notna().mean()))
P('   cells with a windowed goal difference   : %s (%.4f)'
  % (format(int(CELL.gd_per_match.notna().sum()), ',d'), CELL.gd_per_match.notna().mean()))
P('   cells with windowed goals scored        : %s (%.4f)'
  % (format(int(CELL.gs_per_match.notna().sum()), ',d'), CELL.gs_per_match.notna().mean()))
P()
P('   seasons contributing to the value estimate:')
for k in sorted(CELL._nv.unique()):
    n = int(((CELL._nv == k) & CELL._sv_strict.notna()).sum())
    if n:
        P('      %d season(s): %s cells (%.4f)' % (k, format(n, ',d'), n / len(CELL)))
P('   search radius actually required:')
for r in sorted(CELL._rv.dropna().unique()):
    n = int((CELL._rv == r).sum())
    P('      radius %d: %s cells (%.4f)' % (r, format(n, ',d'), n / len(CELL)))

# ---------------------------------------------------------------- 4. measure choice
head('4. MEASURE CHOICE, PER COMPETITION-SEASON')
P('   One measure per competition-season, so a ranking never mixes euros with goals.')
P()
lcov = (S1.assign(wn=S1.minutes * S1.mv_start_eur.notna())
        .groupby(['comp', 'season']).agg(wn=('wn', 'sum'), mins=('minutes', 'sum')).reset_index())
lcov['league_cover'] = lcov.wn / lcov.mins.replace(0, np.nan)
# window-average the SAME quantity the threshold was calibrated on
lw = []
for comp, g in lcov.groupby('comp'):
    g = g.set_index('season').league_cover
    for s in g.index:
        w = [g.get(s + o) for o in (-1, 0, 1)]
        w = [v for v in w if pd.notna(v)]
        lw.append({'comp': comp, 'season': s, 'league_cover_win': float(np.mean(w))})
LW = pd.DataFrame(lw).merge(lcov[['comp', 'season', 'league_cover']], on=['comp', 'season'])
LW = LW.merge(GATE[['comp', 'season', 'def_valid', 'identity_ratio']], on=['comp', 'season'],
              how='left')
# A measure may only rank a competition-season if MOST of its clubs actually carry it. Otherwise
# the percentile boundaries are computed on a biased subset -- the "top 15%" would be the top 15%
# of whichever clubs happen to be measured, not of the league. The same completeness requirement
# applies to both measures, so neither is held to a weaker standard than the other.
sh = (CELL.groupby(['comp', 'season'])
      .agg(n_clubs=('club', 'nunique'),
           n_value=('squad_value_eur', lambda s: int(s.notna().sum())),
           n_gd=('gd_per_match', lambda s: int(s.notna().sum())),
           n_gs=('gs_per_match', lambda s: int(s.notna().sum()))).reset_index())
sh['share_value'] = sh.n_value / sh.n_clubs
sh['share_gd'] = sh.n_gd / sh.n_clubs
sh['share_gs'] = sh.n_gs / sh.n_clubs
LW = LW.merge(sh, on=['comp', 'season'], how='left')
val_ok = (LW.share_value >= SHARE_MIN) & (LW.n_value >= MIN_CLUBS)
gd_ok = (LW.share_gd >= SHARE_MIN) & (LW.n_gd >= MIN_CLUBS)
gs_ok = (LW.share_gs >= SHARE_MIN) & (LW.n_gs >= MIN_CLUBS)
# 1. value where its reliability is strongly established (C00: persistence 0.61-0.81 vs GD's
#    0.30-0.56);  2. otherwise the designated goal-difference fallback, which may draw on an
#    adjacent gate-valid season;  3. otherwise value down to the measured crossover at 0.25,
#    reached only when the designated fallback is unavailable;  4. otherwise no tier.
LW['measure'] = np.select(
    [(LW.league_cover_win >= LEAGUE_COVER_MIN) & val_ok,
     gd_ok,
     (LW.league_cover_win >= LEAGUE_COVER_CROSSOVER) & val_ok,
     gs_ok],
    ['value', 'goal_difference', 'value', 'goals_scored'], default='none')
LW['marginal_value'] = ((LW.measure == 'value')
                        & (LW.league_cover_win < LEAGUE_COVER_MIN))
P('   value where coverage >= %.2f ................ %s comp-seasons'
  % (LEAGUE_COVER_MIN, format(int(((LW.measure == 'value') & ~LW.marginal_value).sum()), ',d')))
P('   goal-difference fallback ................... %s'
  % format(int((LW.measure == 'goal_difference').sum()), ',d'))
P('   value at marginal coverage [%.2f, %.2f) ..... %s   (no fallback available)'
  % (LEAGUE_COVER_CROSSOVER, LEAGUE_COVER_MIN, format(int(LW.marginal_value.sum()), ',d')))
P('   goals-scored last resort .................. %s   (conceded goals unusable)'
  % format(int((LW.measure == 'goals_scored').sum()), ',d'))
P('   no usable measure .......................... %s'
  % format(int((LW.measure == 'none').sum()), ',d'))
P()
P('   %-18s %10s %10s' % ('measure', 'comp-seasons', 'share'))
P('-' * 104)
for m, n in LW.measure.value_counts().items():
    P('   %-18s %10s %10.4f' % (m, format(n, ',d'), n / len(LW)))
LW.to_csv(os.path.join(OUT, 'c01_measure_by_comp_season.csv'), index=False, encoding='utf-8-sig')

CELL = CELL.merge(LW[['comp', 'season', 'measure', 'league_cover', 'league_cover_win']],
                  on=['comp', 'season'], how='left')
CELL['strength'] = np.select(
    [CELL.measure == 'value', CELL.measure == 'goal_difference',
     CELL.measure == 'goals_scored'],
    [CELL.squad_value_eur, CELL.gd_per_match, CELL.gs_per_match], default=np.nan)

# ---------------------------------------------------------------- 5. ranking and tiers
head('5. RANKING AND TIER ASSIGNMENT')
CELL['n_ranked'] = CELL.groupby(['comp', 'season']).strength.transform(lambda s: s.notna().sum())
CELL['n_clubs_in_league'] = CELL.groupby(['comp', 'season']).club.transform('nunique')
ok = CELL.strength.notna() & (CELL.n_ranked >= MIN_CLUBS)
CELL['club_strength_pct'] = np.nan
CELL.loc[ok, 'club_strength_pct'] = (CELL[ok].groupby(['comp', 'season']).strength
                                     .rank(pct=True, ascending=False))
r = CELL.club_strength_pct
CELL['club_tier'] = np.select([r <= CUTS[0], r <= CUTS[1], r <= CUTS[2], r <= CUTS[3]],
                              [1, 2, 3, 4], default=np.nan)
CELL['strength_measure'] = np.where(
    CELL.club_tier.isna(), 'none',
    np.where(CELL.measure != 'value', CELL.measure,
             np.where(CELL._value_low_cov, 'value_low_coverage', 'value')))

P('   cells with a club tier : %s of %s  (%.4f)'
  % (format(int(CELL.club_tier.notna().sum()), ',d'), format(len(CELL), ',d'),
     CELL.club_tier.notna().mean()))
P()
P('   %-10s %12s %10s' % ('club tier', 'cells', 'share'))
P('-' * 104)
vc = CELL.club_tier.value_counts().sort_index()
for t, n in vc.items():
    P('   %-10d %12s %10.4f' % (t, format(n, ',d'), n / CELL.club_tier.notna().sum()))
P()
P('   by measure used:')
for m, n in CELL[CELL.club_tier.notna()].strength_measure.value_counts().items():
    P('      %-18s %s (%.4f)' % (m, format(n, ',d'), n / int(CELL.club_tier.notna().sum())))
P()
P('   cells WITHOUT a tier, by reason:')
no = CELL[CELL.club_tier.isna()]
P('      competition-season has no usable measure : %s'
  % format(int((no.measure == 'none').sum()), ',d'))
P('      fewer than %d ranked clubs                 : %s'
  % (MIN_CLUBS, format(int(((no.measure != 'none') & (no.n_ranked < MIN_CLUBS)).sum()), ',d')))
P('      club lacks the competition-season measure : %s'
  % format(int(((no.measure != 'none') & (no.n_ranked >= MIN_CLUBS)).sum()), ',d'))

# ---------------------------------------------------------------- 6. write
head('6. THE RESOURCE')
CT = CELL[['club', 'season', 'comp', 'country', 'tier', 'club_tier', 'club_strength_pct',
           'strength_measure', 'n_clubs_in_league', 'squad_value_eur', 'gd_per_match',
           'gs_per_match']].copy()
CT['club_tier'] = CT.club_tier.astype('Int8')
CT['season'] = CT.season.astype('int16')
CT['n_clubs_in_league'] = CT.n_clubs_in_league.astype('int16')
CT = CT.sort_values(['comp', 'season', 'club_strength_pct']).reset_index(drop=True)
assert len(CT) == len(CT.drop_duplicates(['club', 'season', 'comp'])), 'resource key not unique'
assert CT.club_tier.dropna().isin([1, 2, 3, 4]).all(), 'tier outside 1-4'
CT.to_parquet(os.path.join(DATA, 'club_tier.parquet'), index=False)
CT.to_csv(os.path.join(DATA, 'club_tier.csv'), index=False, encoding='utf-8-sig')
P('   written: data/club_tier.parquet  (%s rows x %d columns)' % (format(len(CT), ',d'),
                                                                  CT.shape[1]))
P('   written: data/club_tier.csv')
P()
P('   columns: %s' % ', '.join(CT.columns))
P()
P('=' * 104)
P('END OF C01 -- standalone resource built; NOT attached to any shared dataset.')
P('=' * 104)
with open(os.path.join(OUT, 'c01_build.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
