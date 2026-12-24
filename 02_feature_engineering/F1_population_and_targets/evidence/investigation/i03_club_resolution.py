# -*- coding: utf-8 -*-
"""INVESTIGATION 3 (brief section 6, continued) - resolving clubs the way the register intends.

i02 showed that a bare label lookup resolves only 1,587 of 6,024 Wyscout club labels to a single
project entity. That is not a defect of the register: it splits a shared label deliberately
(SHARED_LABEL_ENTITY_CLUSTERS records `resolution = SPLIT_BY_COUNTRY`) and supplies
`project_club_competitions` precisely so that the ambiguity can be resolved by the competition the
club-season was actually played in. This script resolves on (label, competition) and re-measures.

It also tests the Stage 1 normalisation's two real defects, measured rather than asserted:
  - it strips II / B / U19 / U21 / U23 / Reserves, so every reserve side collapses onto its first team;
  - it strips legal-form tokens aggressively, merging clubs the register proves distinct.

Writes investigation/out/i03_*.csv
"""
import os, re, sys, json, unicodedata, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
LE   = os.path.join(ROOT, 'live_enrichment')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-64s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

PCE = pd.read_csv(os.path.join(LE, 'state', 'club_mapping', 'evidence',
                               'PROJECT_CLUB_ENTITIES.csv'), encoding='utf-8-sig', low_memory=False)
TMW = pd.read_csv(os.path.join(LE, 'datasets', 'TM_WYSCOUT_CLUB_MAPPING.csv'),
                  encoding='utf-8-sig', low_memory=False)

# ---------------------------------------------------------------- 1. (label, competition) index
P("\n=== 1. the register resolved on (label, competition) ===")
IDX = collections.defaultdict(set)      # (label, competition) -> {entity}
LBL = collections.defaultdict(set)      # label -> {entity}
META = {}
for r in PCE.itertuples():
    labs = {str(r.project_club_label)}
    labs |= {v.strip() for v in str(r.label_variants or '').split(';') if v.strip()}
    comps = {c.strip() for c in str(r.project_club_competitions or '').split(';') if c.strip()}
    META[r.project_club_entity_id] = (r.project_club_country, r.project_club_team_level,
                                      r.project_club_label)
    for l in labs:
        LBL[l].add(r.project_club_entity_id)
        for c in comps:
            IDX[(l, c)].add(r.project_club_entity_id)
rec('(label, competition) keys in the register', len(IDX))
rec('label-only keys', len(LBL))

C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'wy', 'season', 'club', 'comp', 'in_scope', 'minutes'])
pairs = C[['club', 'comp']].drop_duplicates()
rec('distinct (club, competition) pairs in the club history', len(pairs))
def resolve(lab, comp):
    s = IDX.get((lab, comp))
    if s and len(s) == 1: return list(s)[0], 'label+competition'
    if s and len(s) > 1:  return None, 'ambiguous_even_with_competition'
    s = LBL.get(lab)
    if not s: return None, 'label_absent'
    if len(s) == 1: return list(s)[0], 'label_unique'
    return None, 'label_shared_no_competition_match'
res = [resolve(a, b) for a, b in zip(pairs.club, pairs.comp)]
pairs['entity'] = [r[0] for r in res]; pairs['how'] = [r[1] for r in res]
P("    %s" % dict(pairs.how.value_counts()))
rec('(club, competition) pairs resolved to one entity', int(pairs.entity.notna().sum()),
    '%.1f%%' % (100.0 * pairs.entity.notna().mean()))
cs = C.merge(pairs, on=['club', 'comp'], how='left')
rec('club-seasons resolved', int(cs.entity.notna().sum()),
    '%.2f%% of %s' % (100.0 * cs.entity.notna().mean(), F(len(cs))))
rec('  of the IN-SCOPE club-seasons', int(cs[cs.in_scope.astype(bool)].entity.notna().sum()),
    '%.2f%%' % (100.0 * cs[cs.in_scope.astype(bool)].entity.notna().mean()))
pairs.to_csv(os.path.join(OUT, 'i03_club_resolution.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 2. the arrival endpoints
P("\n=== 2. coverage on the arrival endpoints ===")
KEY = {(a, b): e for a, b, e in zip(pairs.club, pairs.comp, pairs.entity) if e}
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                    columns=['pid', 'season_s', 'club_s', 'comp_s', 'season_d', 'club_d', 'comp_d',
                             'gap', 'stratum', 'in_primary_dataset', 'transfer_evidence'])
A['e_s'] = [KEY.get((a, b)) for a, b in zip(A.club_s, A.comp_s)]
A['e_d'] = [KEY.get((a, b)) for a, b in zip(A.club_d, A.comp_d)]
rec('arrivals', len(A))
rec('  source club resolved', int(A.e_s.notna().sum()), '%.1f%%' % (100.0 * A.e_s.notna().mean()))
rec('  destination club resolved', int(A.e_d.notna().sum()),
    '%.1f%%' % (100.0 * A.e_d.notna().mean()))
rec('  BOTH resolved', int((A.e_s.notna() & A.e_d.notna()).sum()),
    '%.1f%%' % (100.0 * (A.e_s.notna() & A.e_d.notna()).mean()))

# ---------------------------------------------------------------- 3. the Transfermarkt side
P("\n=== 3. the Transfermarkt crosswalk's reach over the transfer records ===")
T2E, TRUST = {}, {}
for r in TMW.itertuples():
    T2E[int(r.tm_club_id)] = r.project_club_entity_id
    TRUST[int(r.tm_club_id)] = (str(r.trust_level), bool(r.country_agrees),
                                str(r.expert_review_result))
TR = pd.read_csv(os.path.join(ROOT, 'Values_Transfers_Injuries', 'transfers.csv'),
                 encoding='utf-8-sig', low_memory=False,
                 usecols=['wyscout_id', 'date', 'from_club', 'from_club_id', 'to_club',
                          'to_club_id', 'is_loan'])
TR['wy'] = TR.wyscout_id.astype('Int64').astype(str)
W2P = C[['wy', 'pid']].drop_duplicates()
TR = TR.merge(W2P, on='wy', how='inner')
rec('transfer rows for players in the club history', len(TR))
TR['f_e'] = TR.from_club_id.astype('Int64').map(T2E)
TR['t_e'] = TR.to_club_id.astype('Int64').map(T2E)
rec('  destination club id resolved through the crosswalk', int(TR.t_e.notna().sum()),
    '%.1f%%' % (100.0 * TR.t_e.notna().mean()))
# how far could the crosswalk reach if it covered every club the ARRIVALS need?
need = set(A.e_d.dropna()) | set(A.e_s.dropna())
have = set(T2E.values())
rec('project entities the arrival population needs', len(need))
rec('  of those present in the TM crosswalk', len(need & have),
    '%.1f%%' % (100.0 * len(need & have) / max(len(need), 1)))

# ---------------------------------------------------------------- 4. identifier-based evidence
P("\n=== 4. evidence recomputed on resolved identifiers ===")
PAIR = set(zip(TR.pid, TR.f_e.astype(str), TR.t_e.astype(str)))
INTO = set(zip(TR.pid, TR.t_e.astype(str)))
A['id_pair'] = [(p, str(a), str(b)) in PAIR for p, a, b in zip(A.pid, A.e_s, A.e_d)]
A['id_into'] = [(p, str(b)) in INTO for p, b in zip(A.pid, A.e_d)]
A['resolvable'] = A.e_s.notna() & A.e_d.notna() & A.e_s.map(lambda e: e in have) \
                  & A.e_d.map(lambda e: e in have)
rec('arrivals whose BOTH endpoints are covered by the TM crosswalk', int(A.resolvable.sum()),
    '%.2f%% - the ceiling for identifier matching' % (100.0 * A.resolvable.mean()))
sub = A[A.resolvable]
rec('  of those, exact source->destination pair on record', int(sub.id_pair.sum()),
    '%.1f%% of the resolvable arrivals' % (100.0 * sub.id_pair.mean() if len(sub) else 0))
rec('  of those, Stage 1 name matching also said verified',
    int((sub.transfer_evidence == 'verified').sum()),
    '%.1f%%' % (100.0 * (sub.transfer_evidence == 'verified').mean() if len(sub) else 0))
agree = int((sub.id_pair == (sub.transfer_evidence == 'verified')).sum())
rec('  the two approaches agree on', agree,
    '%.1f%% of the resolvable arrivals' % (100.0 * agree / max(len(sub), 1)))
rec('  name says verified, identifiers do not',
    int(((sub.transfer_evidence == 'verified') & ~sub.id_pair).sum()))
rec('  identifiers say verified, name does not',
    int((sub.id_pair & (sub.transfer_evidence != 'verified')).sum()))
A.to_csv(os.path.join(OUT, 'i03_arrival_resolution.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 5. normalisation defects, measured
P("\n=== 5. the two measurable defects of the Stage 1 normalisation ===")
def norm_s1(s):
    """exactly what s07_destination.py used"""
    if s is None or (isinstance(s, float) and np.isnan(s)): return ''
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii').lower()
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'[^a-z0-9 ]', ' ', s)
    toks = [t for t in s.split() if t not in {
        'fc', 'cf', 'sc', 'ac', 'cd', 'ad', 'sv', 'tsv', 'vfl', 'vfb', 'fk', 'nk', 'hk', 'ks',
        'as', 'ss', 'us', 'rc', 'sk', 'if', 'bk', 'ik', 'aif', 'club', 'de', 'futbol', 'calcio',
        'city', 'the', 'u21', 'u23', 'u19', 'ii', 'b', 'reserves', 'reserve', 'youth'}]
    return ' '.join(toks) if toks else re.sub(r'[^a-z0-9]', '', s)
def norm_strict(s):
    """the same, but KEEPING every team-level token, so a reserve side stays distinct"""
    if s is None or (isinstance(s, float) and np.isnan(s)): return ''
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii').lower()
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'[^a-z0-9 ]', ' ', s)
    toks = [t for t in s.split() if t not in {'fc', 'cf', 'sc', 'ac', 'club', 'the'}]
    return ' '.join(toks) if toks else re.sub(r'[^a-z0-9]', '', s)

WY = pd.DataFrame({'club': sorted(set(C.club))})
WY['n1'] = WY.club.map(norm_s1); WY['n2'] = WY.club.map(norm_strict)
for col, lab in (('n1', 'Stage 1 normalisation'), ('n2', 'team-level-preserving variant')):
    g = WY.groupby(col).club.apply(list)
    g = g[g.map(len) > 1]
    rec('%s: labels merged with another label' % lab, int(g.map(len).sum()),
        '%s groups' % F(len(g)))
# how many of the merges join a reserve side to its first team
g = WY.groupby('n1').club.apply(list); g = g[g.map(len) > 1]
lvlpat = re.compile(r'(^|\s)(ii|iii|b|u1[5-9]|u2[0-3]|res|reserves?|youth|academy)(\s|$)', re.I)
rr = 0
for n, labs in g.items():
    lv = [bool(lvlpat.search(l)) for l in labs]
    if any(lv) and not all(lv): rr += 1
rec('  of those groups, ones joining a reserve/youth side to its first team', rr)
# and how many arrival ENDPOINTS are a reserve/youth side at all
A['src_is_sub'] = A.club_s.map(lambda s: bool(lvlpat.search(str(s))))
A['dst_is_sub'] = A.club_d.map(lambda s: bool(lvlpat.search(str(s))))
rec('arrivals whose SOURCE club is a reserve or youth side', int(A.src_is_sub.sum()))
rec('arrivals whose DESTINATION club is a reserve or youth side', int(A.dst_is_sub.sum()))
rec('  of the admitted primary population',
    int(A[A.in_primary_dataset & (A.src_is_sub | A.dst_is_sub)].shape[0]))
samp = A[A.in_primary_dataset & (A.src_is_sub | A.dst_is_sub)][
    ['pid', 'season_s', 'club_s', 'comp_s', 'season_d', 'club_d', 'comp_d', 'gap',
     'transfer_evidence']].head(40)
samp.to_csv(os.path.join(OUT, 'i03_reserve_side_arrivals.csv'), index=False, encoding='utf-8-sig')
P("    examples of admitted arrivals touching a reserve/youth side:")
for r in samp.head(6).itertuples():
    P("      %s  %s (%s) -> %s (%s)  gap %d  %s"
      % (r.pid, r.club_s, r.comp_s, r.club_d, r.comp_d, r.gap, r.transfer_evidence))

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i03_checks.csv'), index=False, encoding='utf-8-sig')
