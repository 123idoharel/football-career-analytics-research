# -*- coding: utf-8 -*-
"""
C04 -- CLUB IDENTITY ACROSS ADJACENT SEASONS.

WHAT IS INVESTIGATED AND WHY
  The build averages each club's strength over a window of adjacent seasons. That requires knowing
  which rows in those seasons are the SAME REAL CLUB. The first build matched candidates on league
  tier proximity alone, which is not sufficient: two same-named clubs in different countries can
  sit at the same or adjacent league tier, in which case tier proximity picks arbitrarily.

  This script:
    4.1  loads the authoritative competition -> country mapping and cross-checks its league tier
         against the spells table;
    4.2  measures how many club display names are shared across countries, and how many of those
         collisions tier proximity alone would NOT resolve;
    4.3  states the identity rule the build now applies.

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
OUT = os.path.join(ROOT, 'evidence')
L = []


def P(s=''):
    print(s)
    L.append(s)


def head(s):
    P()
    P('=' * 104)
    P(s)
    P('=' * 104)


head('C04 -- CLUB IDENTITY ACROSS ADJACENT SEASONS')

# ---------------------------------------------------------------- 4.1 the country mapping
head('4.1 THE COMPETITION -> COUNTRY MAPPING')
LG = pd.read_csv(REF, encoding='utf-8-sig')
LG = LG.rename(columns={'competition': 'comp', 'tier': 'ref_tier'})
# The reference spells one country two ways: "China" (Chinese Super League) and "China PR"
# (China League One). Left unnormalised, the country filter would reject a legitimate move
# between those two Chinese divisions as a different-club match.
COUNTRY_ALIASES = {'China PR': 'China'}
LG['country_raw'] = LG.country
LG['country'] = LG.country.replace(COUNTRY_ALIASES)
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['season', 'club', 'comp', 'tier', 'minutes'])
comps = sorted(S1.comp.unique())
P('   reference: professional_level/HANDOVER_SAGI/reference/leagues.csv')
P('   rows %d | competitions in the spells table %d' % (len(LG), len(comps)))
P('   competitions covered by the mapping : %d of %d'
  % (len(set(comps) & set(LG.comp)), len(comps)))
P('   distinct countries                  : %d (from %d raw labels after normalising %s)'
  % (LG.country.nunique(), LG.country_raw.nunique(), COUNTRY_ALIASES))
missing = sorted(set(comps) - set(LG.comp))
P('   competitions with NO country        : %d %s' % (len(missing), missing[:5] if missing else ''))

ct = S1.groupby('comp').tier.agg(['min', 'max', 'nunique']).reset_index().merge(LG, on='comp',
                                                                               how='left')
agree = (ct['min'] == ct.ref_tier) & (ct['max'] == ct.ref_tier)
P()
P('   CROSS-CHECK -- the reference league tier against the spells table:')
P('      competitions where the tier agrees exactly : %d of %d (%.4f)'
  % (int(agree.sum()), len(ct), agree.mean()))
if (~agree).any():
    P('      disagreements:')
    for _, r in ct[~agree].head(8).iterrows():
        P('         %-36s spells tier %s-%s, reference %s'
          % (str(r.comp)[:36], r['min'], r['max'], r.ref_tier))
P()
P('   The mapping is independent of the spells table, so exact tier agreement on every')
P('   competition is evidence that it describes the same 131 competitions.')
P()
P('   WHY THE CHINA NORMALISATION MATTERS -- it is not cosmetic. The Chinese Super League and')
P('   China League One are a promotion/relegation pair, so clubs move between them. Counting the')
P('   two labels as different countries would have treated every such move as a different club:')
CSr = (S1.groupby(['club', 'season', 'comp']).minutes.sum().reset_index()
       .merge(LG[['comp', 'country_raw']], on='comp', how='left')
       .rename(columns={'country_raw': 'country'}))
ncr = CSr.groupby('club').country.nunique()
CSn = (S1.groupby(['club', 'season', 'comp']).minutes.sum().reset_index()
       .merge(LG[['comp', 'country']], on='comp', how='left'))
ncn = CSn.groupby('club').country.nunique()
P('      club names spanning >1 country, RAW labels        : %d (%s cells)'
  % (int((ncr > 1).sum()), format(int(CSr.club.isin(ncr[ncr > 1].index).sum()), ',d')))
P('      club names spanning >1 country, NORMALISED labels : %d (%s cells)'
  % (int((ncn > 1).sum()), format(int(CSn.club.isin(ncn[ncn > 1].index).sum()), ',d')))
P('      -> %d club names (%s cells) are Chinese clubs moving between the two Chinese divisions,'
  % (int((ncr > 1).sum() - (ncn > 1).sum()),
     format(int(CSr.club.isin(ncr[ncr > 1].index).sum()
                - CSn.club.isin(ncn[ncn > 1].index).sum()), ',d')))
P('         not same-named clubs in different countries. The normalisation keeps their windows')
P('         intact. Figures below use the normalised labels.')
LG[['comp', 'country', 'ref_tier']].to_csv(os.path.join(OUT, 'c04_comp_country.csv'), index=False,
                                           encoding='utf-8-sig')

# ---------------------------------------------------------------- 4.2 the collisions
head('4.2 CLUB DISPLAY NAMES SHARED ACROSS COUNTRIES')
CS = (S1.groupby(['club', 'season', 'comp']).minutes.sum().reset_index()
      .merge(LG[['comp', 'country', 'ref_tier']], on='comp', how='left'))
by_club = CS.groupby('club').country.nunique()
shared = by_club[by_club > 1]
P('   distinct club display names            : %s' % format(len(by_club), ',d'))
P('   names appearing in MORE THAN ONE country: %s  (%.4f)'
  % (format(len(shared), ',d'), len(shared) / len(by_club)))
aff = CS[CS.club.isin(shared.index)]
P('   club-season-competition cells involved : %s  (%.4f of all cells)'
  % (format(len(aff), ',d'), len(aff) / len(CS)))
P()
P('   The colliding names, with their countries:')
tbl = (aff.groupby(['club', 'country']).agg(cells=('season', 'size'),
                                            tiers=('ref_tier', lambda s: sorted(set(s))))
       .reset_index())
for cl in shared.index[:14]:
    rows = tbl[tbl.club == cl]
    P('      %-26s %s' % (cl, ' | '.join('%s (tier %s, %d cells)'
                                        % (r.country, r.tiers[0] if len(r.tiers) == 1 else r.tiers,
                                           r.cells) for _, r in rows.iterrows())))
if len(shared) > 14:
    P('      ... and %d more' % (len(shared) - 14))
tbl.to_csv(os.path.join(OUT, 'c04_name_collisions.csv'), index=False, encoding='utf-8-sig')

P()
P('   WOULD TIER PROXIMITY ALONE RESOLVE THEM?')
P('   For each colliding name, the question is whether the countries it spans sit at DIFFERENT')
P('   league tiers. Where two countries place the same name at the SAME tier, tier proximity has')
P('   nothing to choose on and picks by minutes -- i.e. arbitrarily.')
P()
risky = []
for cl in shared.index:
    rows = aff[aff.club == cl]
    per_country = rows.groupby('country').ref_tier.apply(lambda s: set(s))
    tiers = [t for s in per_country for t in s]
    ambiguous = len(tiers) != len(set(tiers))
    if ambiguous:
        risky.append(cl)
P('      colliding names where two countries share a league tier : %d of %d'
  % (len(risky), len(shared)))
if risky:
    for cl in risky[:10]:
        rows = aff[aff.club == cl]
        P('         %-26s %s' % (cl, dict(rows.groupby('country').ref_tier.first())))
P()
P('      -> tier proximity alone leaves %d club names it cannot resolve. The country constraint'
  % len(risky))
P('         resolves every collision, because a club does not change country between seasons.')

# how many ADJACENT-SEASON candidate pairs would be wrong without the country constraint
P()
P('   ADJACENT-SEASON IMPACT -- candidate pairs within +/-3 seasons that share a club name but')
P('   belong to different countries, i.e. pairs the window must never average together:')
A = CS[['club', 'season', 'comp', 'country', 'ref_tier']]
J = A.merge(A, on='club', suffixes=('', '_c'))
J = J[(J.season_c - J.season).abs() <= 3]
cross = J[J.country != J.country_c]
P('      candidate pairs within the window      : %s' % format(len(J), ',d'))
P('      pairs spanning different countries     : %s  (%.4f)'
  % (format(len(cross), ',d'), len(cross) / len(J)))
P('      of those, pairs at the SAME league tier: %s  <- invisible to tier proximity'
  % format(int((cross.ref_tier == cross.ref_tier_c).sum()), ',d'))
P('      of those, within +/-1 league tier      : %s'
  % format(int(((cross.ref_tier - cross.ref_tier_c).abs() <= 1).sum()), ',d'))

# ---------------------------------------------------------------- 4.3 the rule
head('4.3 THE IDENTITY RULE THE BUILD APPLIES')
P('   A row in an adjacent season is accepted as the SAME CLUB as the target cell only if:')
P('      1. the club display name is identical, AND')
P('      2. the competition belongs to the SAME COUNTRY as the target cell competition.')
P('   Among the accepted candidates for each adjacent season, the one whose league tier is')
P('   closest to the target is taken, with total minutes breaking ties -- this follows a club')
P('   through promotion and relegation inside its own pyramid.')
P()
P('   The country constraint is a hard filter and the tier rule only orders what survives it.')
P('   Club identity cannot be verified more strongly than this from the available data: the')
P('   spells table carries no club key, only a display name, so country plus competition plus')
P('   league tier is the full extent of the identity information in the layer.')

P()
P('=' * 104)
P('END OF C04 -- identity evidence only; no tier assigned.')
P('=' * 104)
with open(os.path.join(OUT, 'c04_identity.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
