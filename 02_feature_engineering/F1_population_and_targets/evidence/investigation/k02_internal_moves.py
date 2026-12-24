# -*- coding: utf-8 -*-
"""INVESTIGATION K02 (brief section 1 / U1) - internal first-team / reserve-team movements.

The brief approves excluding a transfer between the first team and the reserve team of the SAME club
family from the destination-performance population, while keeping those clubs themselves eligible: a
genuine external transfer involving a reserve side stays in the research population.

The exclusion therefore rests entirely on the club-family relationship being right. A wrong family
would either remove a real transfer between two independent clubs or keep an internal promotion. This
script verifies the relationship four ways before the rule is applied:

  R1  every candidate pair really is two DIFFERENT levels of one base name, never two clubs that merely
      normalise onto the same string.
  R2  the two sides are corroborated as one club by CONCURRENCY - players who hold both sides inside a
      single season, which only an affiliated team structure produces.
  R3  the two sides are corroborated as one club by SHARED SQUAD FLOW across the whole history.
  R4  the surviving candidates are listed in full, one line each, for inspection.

It then measures exactly what the exclusion costs, and separately measures the external transfers
INVOLVING a reserve side, which must survive.

Writes investigation/out/k02_*.csv
READ-ONLY on every source.
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
sys.path.insert(0, os.path.join(STG, 'scripts'))
import clublib
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
# the population that meets every other admission condition, BEFORE U1 is applied - that is the frame
# the exclusion acts on, so it is the frame the figures must be measured against
PRE = A[(A.stratum == 'primary') & A.rule1_ok & A.src_season_eligible & A.src_exposure_ok
        & A.pos.notna()].copy()
AD = PRE
rec('observations meeting every admission condition before U1', len(PRE))
rec('  of those, admitted after U1', int(PRE.in_primary_dataset.sum()))
rec('  flagged same_club_family', int(AD.same_club_family.sum()))
rec('  distinct players behind them', AD[AD.same_club_family].pid.nunique())

SF = AD[AD.same_club_family].copy()

# ---------------------------------------------------------------- R1. is it really one club family?
P("\n=== R1. the family relationship, pair by pair ===")
SF['base_s'] = SF.club_s.map(clublib.base_name)
SF['base_d'] = SF.club_d.map(clublib.base_name)
rec('pairs whose normalised base names agree', int((SF.base_s == SF.base_d).sum()), 'must be all')
rec('pairs where the two sides sit at the SAME team level',
    int((SF.level_s == SF.level_d).sum()),
    'a same-level pair is NOT an internal promotion - it would be a normalisation collision')
same_lvl = SF[SF.level_s == SF.level_d]
if len(same_lvl):
    P(same_lvl[['pid', 'club_s', 'level_s', 'club_d', 'level_d']].to_string())
P("  level transitions:")
for (a, b), n in SF.groupby(['level_s', 'level_d']).size().sort_values(ascending=False).items():
    P("      %-8s -> %-8s  %5s" % (a, b, F(n)))

# the distinct club pairs, which is what actually has to be right
PR = (SF.groupby(['club_s', 'level_s', 'club_d', 'level_d'])
        .agg(observations=('obs_id', 'size'), players=('pid', 'nunique'),
             comps_s=('comp_s', lambda s: '|'.join(sorted(set(map(str, s))))),
             comps_d=('comp_d', lambda s: '|'.join(sorted(set(map(str, s))))))
        .reset_index())
rec('distinct club pairs behind the flagged observations', len(PR))

# ---------------------------------------------------------------- R2/R3. independent corroboration
P("\n=== R2/R3. is the pair corroborated as ONE club by squad behaviour? ===")
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes'])
C['club_key'] = C.club.map(clublib.club_key)
# concurrency: the two sides held by one player inside ONE season. Independent clubs do not share a
# squad inside a season; an affiliated reserve side does, continually.
held = C.groupby(['pid', 'season']).club_key.apply(set)
conc = collections.Counter()
for s in held:
    ks = sorted(s)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            conc[(ks[i], ks[j])] += 1
def pair_key(a, b):
    ka, kb = clublib.club_key(a), clublib.club_key(b)
    return (ka, kb) if ka <= kb else (kb, ka)
PR['concurrent_player_seasons'] = [conc.get(pair_key(a, b), 0)
                                   for a, b in zip(PR.club_s, PR.club_d)]
# squad flow: players who appear at both sides at any time
at = collections.defaultdict(set)
for p, k in zip(C.pid, C.club_key): at[k].add(p)
PR['shared_players_ever'] = [len(at.get(clublib.club_key(a), set())
                                 & at.get(clublib.club_key(b), set()))
                             for a, b in zip(PR.club_s, PR.club_d)]
rec('club pairs corroborated by concurrent player-seasons (>0)',
    int((PR.concurrent_player_seasons > 0).sum()), 'out of %d pairs' % len(PR))
rec('club pairs corroborated by shared squad members (>0)',
    int((PR.shared_players_ever > 0).sum()))
rec('club pairs with NEITHER corroboration',
    int(((PR.concurrent_player_seasons == 0) & (PR.shared_players_ever == 0)).sum()),
    'these would be the doubtful families')
un = PR[(PR.concurrent_player_seasons == 0) & (PR.shared_players_ever == 0)]
if len(un):
    P("\n  pairs with no squad-level corroboration:")
    P(un[['club_s', 'level_s', 'club_d', 'level_d', 'observations']].to_string())

# ---------------------------------------------------------------- R4. the full list
PR = PR.sort_values('observations', ascending=False)
PR.to_csv(os.path.join(OUT, 'k02_internal_pairs.csv'), index=False, encoding='utf-8-sig')
P("\n=== R4. every club pair to be excluded ===")
P("  %-28s %-8s %-28s %-8s %5s %5s %6s %6s"
  % ('source club', 'level', 'destination club', 'level', 'obs', 'plyr', 'concur', 'shared'))
for r in PR.itertuples():
    P("  %-28s %-8s %-28s %-8s %5d %5d %6d %6d"
      % (str(r.club_s)[:28], r.level_s, str(r.club_d)[:28], r.level_d, r.observations,
         r.players, r.concurrent_player_seasons, r.shared_players_ever))

# ---------------------------------------------------------------- R5. what the rule CANNOT see
P("\n=== R5. the coverage limit: reserve sides that do not carry a level suffix ===")
# The family relationship is read from the club LABEL. A reserve side named with a suffix - "Ajax II",
# "Getafe B" - is caught. A reserve side with its own proper name - Valencia Mestalla, Betis Deportivo,
# Real Madrid Castilla - is not, because nothing in the label says so and there is no adjudicated
# parent-club crosswalk in the project: PROJECT_CLUB_ENTITIES.csv carries a team LEVEL but no parent.
# Inferring the relationship from squad concurrency would also capture feeder and partner clubs, which
# are different entities and whose transfers the brief keeps. The residual is therefore MEASURED here
# and left for decision, not acted on - D5 forbids permissive matching to maximise coverage.
NF = AD[~AD.same_club_family].copy()
NP = (NF.groupby(['club_s', 'club_d']).agg(observations=('obs_id', 'size')).reset_index())
NP['concurrent_player_seasons'] = [conc.get(pair_key(a, b), 0)
                                   for a, b in zip(NP.club_s, NP.club_d)]
for thr in (1, 5, 10, 20):
    sel = NP[NP.concurrent_player_seasons >= thr]
    rec('club pairs of DIFFERENT families sharing a squad in >=%d player-seasons' % thr,
        len(sel), '%s admitted observations' % F(int(sel.observations.sum())))
P("  the twenty strongest such pairs - affiliation, feeder, partner or a renamed reserve side:")
for r in NP.sort_values('concurrent_player_seasons', ascending=False).head(20).itertuples():
    P("      %-30s -> %-30s  concurrency %4d   obs %3d"
      % (str(r.club_s)[:30], str(r.club_d)[:30], r.concurrent_player_seasons, r.observations))
NP.sort_values('concurrent_player_seasons', ascending=False).head(400).to_csv(
    os.path.join(OUT, 'k02_cross_family_concurrency.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- R6. how large is that residual?
P("\n=== R6. the residual, under two auditable readings ===")
# (a) NAME CONTAINMENT with an explicit reserve designator. Not fuzzy matching: the longer label must
#     begin with the whole shorter label and continue with a word from a closed list.
DESIG = ['castilla', 'atletico', 'atletic', 'mestalla', 'promesas', 'next gen', 'talang',
         'deportivo', 'reserves', 'reserve', 'akademi', 'academy', 'amateure', 'amadores',
         'juniors', 'segunda', 'farm']
def containment(a, b):
    x, y = sorted([clublib.base_name(a), clublib.base_name(b)], key=len)
    if not x or x == y or not y.startswith(x + ' '):
        return None
    tail = y[len(x) + 1:].strip()
    return tail if tail in DESIG else None
NP['designator'] = [containment(a, b) for a, b in zip(NP.club_s, NP.club_d)]
sel_a = NP[NP.designator.notna()]
rec('cross-family pairs matched by name containment + a reserve designator', len(sel_a),
    '%s admitted observations' % F(int(sel_a.observations.sum())))
for r in sel_a.sort_values('observations', ascending=False).itertuples():
    P("      %-30s -> %-30s  [%s]  concurrency %4d  obs %3d"
      % (str(r.club_s)[:30], str(r.club_d)[:30], r.designator, r.concurrent_player_seasons,
         r.observations))
# (b) an EXTENDED legal-form list. base_name already drops fc/cf/sc/ac...; it does not drop fk/sk/ks
#     and similar, so "Shamakhi FK" and "Shamakhi II" read as two families.
EXTRA = {'fk', 'sk', 'ks', 'gks', 'mfk', 'zfk', 'fsv', 'msv', 'tsg', 'spvgg', 'rc', 'rcd',
         'ue', 'ud', 'cs', 'sd', 'ca', 'kf', 'sv.', 'jk', 'fh', 'hb', 'ifk', 'gif', 'aif'}
def base2(n):
    return ' '.join(t for t in clublib.base_name(n).split() if t not in EXTRA)
NP['legal_form_only'] = [(base2(a) == base2(b)) and (clublib.base_name(a) != clublib.base_name(b))
                         for a, b in zip(NP.club_s, NP.club_d)]
sel_b = NP[NP.legal_form_only]
rec('cross-family pairs that differ only by a legal-form token', len(sel_b),
    '%s admitted observations' % F(int(sel_b.observations.sum())))
for r in sel_b.sort_values('observations', ascending=False).head(25).itertuples():
    P("      %-30s -> %-30s  concurrency %4d  obs %3d"
      % (str(r.club_s)[:30], str(r.club_d)[:30], r.concurrent_player_seasons, r.observations))
resid = NP[(NP.designator.notna()) | NP.legal_form_only]
rec('TOTAL residual internal moves the approved rule does not reach', len(resid),
    '%s admitted observations' % F(int(resid.observations.sum())))
resid.to_csv(os.path.join(OUT, 'k02_residual_internal.csv'), index=False, encoding='utf-8-sig')
# the cost of extending the legal-form list is not local: it changes club_key, hence the whole
# population, so the collision count over the full label universe is measured before recommending it
LAB = sorted(set(C.club.dropna()))
g1 = collections.Counter(clublib.club_key(x) for x in LAB)
g2 = collections.Counter(base2(x) + ('' if clublib.team_level(x) == 'first'
                                     else '|' + clublib.team_level(x)) for x in LAB)
rec('distinct club identities under the approved key', len([k for k in g1]))
rec('distinct club identities if the legal-form list were extended', len([k for k in g2]),
    'a %d-identity reduction - a population-moving change, not applied' % (len(g1) - len(g2)))

# ---------------------------------------------------------------- the cost of the exclusion
P("\n=== the population impact ===")
rec('observations to be excluded', len(SF))
rec('  distinct players affected', SF.pid.nunique())
rec('  players who LOSE their only observation',
    int(sum(1 for p, n in SF.pid.value_counts().items()
            if n == int((AD.pid == p).sum()))))
P("  by position and setting:")
for (p, s), n in SF.groupby(['pos', 'setting']).size().items():
    P("      %-4s %-7s %5s" % (p, s, F(n)))
P("  by transfer evidence: %s" % SF.transfer_evidence.value_counts().to_dict())
P("  within-season vs cross-season: %s" % SF.same_period.value_counts().to_dict())
rec('remaining admitted observations after the exclusion', len(AD) - len(SF))
rec('  distinct players remaining', AD[~AD.same_club_family].pid.nunique())

# ---------------------------------------------------------------- what must SURVIVE
P("\n=== the external transfers involving a reserve side, which must survive ===")
res = AD[(AD.level_s != 'first') | (AD.level_d != 'first')]
rec('admitted observations where either side is not a first team', len(res))
rec('  of those, internal to one club family (to be excluded)', int(res.same_club_family.sum()))
rec('  of those, a genuine EXTERNAL transfer involving a reserve side',
    int((~res.same_club_family).sum()), 'these stay in the population')
ext = res[~res.same_club_family]
P("  external reserve-side transfers by level pair:")
for (a, b), n in ext.groupby(['level_s', 'level_d']).size().sort_values(ascending=False).items():
    P("      %-8s -> %-8s  %5s" % (a, b, F(n)))
P("  examples:")
P(ext[['pid', 'season_s', 'club_s', 'level_s', 'season_d', 'club_d', 'level_d',
       'transfer_evidence']].head(12).to_string(index=False))
ext[['obs_id', 'pid', 'season_s', 'club_s', 'level_s', 'comp_s', 'season_d', 'club_d',
     'level_d', 'comp_d', 'transfer_evidence', 'pos', 'setting']].to_csv(
    os.path.join(OUT, 'k02_external_reserve_arrivals.csv'), index=False, encoding='utf-8-sig')
SF[['obs_id', 'pid', 'season_s', 'club_s', 'level_s', 'comp_s', 'season_d', 'club_d',
    'level_d', 'comp_d', 'transfer_evidence', 'same_period', 'pos', 'setting']].to_csv(
    os.path.join(OUT, 'k02_internal_observations.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'k02_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote k02_checks.csv, k02_internal_pairs.csv, k02_internal_observations.csv, "
  "k02_external_reserve_arrivals.csv")
