# -*- coding: utf-8 -*-
"""INVESTIGATION 2 (brief section 6) - club identity: what already exists, and how far it reaches.

Stage 1 matched Transfermarkt clubs to Wyscout clubs by normalising names. The brief requires that the
project's existing club identification work be used first. It exists, and it is substantial:

  live_enrichment/datasets/TM_WYSCOUT_CLUB_MAPPING.csv
      4,220 Transfermarkt clubs -> project_club_entity_id, each with trust_level, country_agrees,
      name_basis, football_structural_relation and an expert_review_result.
  live_enrichment/state/club_mapping/evidence/PROJECT_CLUB_ENTITIES.csv
      55,591 project club entities with label, label_variants, country and team level.
  transfermarkt_data_refresh/.../snapshots/TM_REFRESH_clubs.parquet
      8,846 Transfermarkt clubs with club_tm_id and club_type_id (first team / reserve / U-levels).

And, decisively, `transfers.csv` carries `from_club_id` and `to_club_id` - Transfermarkt club
IDENTIFIERS, not names. So both sides of a transfer can be resolved through adjudicated identifiers
rather than through string similarity.

This script inventories the sources, resolves both sides through them, measures coverage against the
actual arrival population, compares the result with name normalisation alone, and inspects the six
categories of case the brief asks about.

Writes investigation/out/i02_*.csv
"""
import os, re, sys, json, glob, unicodedata, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
LE   = os.path.join(ROOT, 'live_enrichment')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out'); os.makedirs(OUT, exist_ok=True)
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-62s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

# ---------------------------------------------------------------- 1. inventory
P("\n=== 1. the sources that already exist ===")
TMW = pd.read_csv(os.path.join(LE, 'datasets', 'TM_WYSCOUT_CLUB_MAPPING.csv'),
                  encoding='utf-8-sig', low_memory=False)
PCE = pd.read_csv(os.path.join(LE, 'state', 'club_mapping', 'evidence',
                               'PROJECT_CLUB_ENTITIES.csv'), encoding='utf-8-sig', low_memory=False)
rec('TM_WYSCOUT_CLUB_MAPPING rows', len(TMW))
rec('  distinct Transfermarkt club ids', TMW.tm_club_id.nunique())
rec('  distinct project club entities', TMW.project_club_entity_id.nunique())
for c in ('trust_level', 'expert_review_result', 'name_basis'):
    if c in TMW.columns:
        P("    %-22s %s" % (c, dict(TMW[c].value_counts().head(6))))
rec('  rows where country_agrees is True', int((TMW.country_agrees == True).sum()))
rec('  rows where automatic_assignment_allowed is True',
    int((TMW.automatic_assignment_allowed == True).sum()))
rec('PROJECT_CLUB_ENTITIES rows', len(PCE))
rec('  entities with a substantial squad', int((PCE.has_substantial_squad == True).sum()))
P("    team levels: %s" % dict(PCE.project_club_team_level.value_counts().head(8)))
tmc = glob.glob(os.path.join(ROOT, 'transfermarkt_data_refresh', 'updates', '*', 'snapshots',
                             'TM_REFRESH_clubs.parquet'))
TMC = None
if tmc:
    TMC = pd.read_parquet(sorted(tmc)[-1])
    rec('TM_REFRESH_clubs rows (%s)' % os.path.basename(os.path.dirname(os.path.dirname(
        sorted(tmc)[-1]))), len(TMC))
    if 'club_type_id' in TMC.columns:
        P("    club_type_id: %s" % dict(TMC.club_type_id.value_counts().head(10)))

# ---------------------------------------------------------------- 2. the Wyscout side
P("\n=== 2. resolving the Wyscout club labels this study uses ===")
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'in_scope', 'minutes'])
WYC = C[['club']].drop_duplicates()
rec('distinct Wyscout club labels in the club history', len(WYC))
# the entity register's own label, plus every recorded label variant
LAB = {}
for lab, eid in zip(PCE.project_club_label, PCE.project_club_entity_id):
    LAB.setdefault(str(lab), set()).add(eid)
nv = 0
for vs, eid in zip(PCE.label_variants.fillna(''), PCE.project_club_entity_id):
    for v in str(vs).split(';'):
        v = v.strip()
        if v:
            LAB.setdefault(v, set()).add(eid); nv += 1
rec('label keys in the entity register', len(LAB), 'including %s variant spellings' % F(nv))
WYC['entities'] = WYC.club.map(lambda s: LAB.get(str(s), set()))
WYC['n_ent'] = WYC.entities.map(len)
rec('Wyscout labels resolving to exactly one project entity', int((WYC.n_ent == 1).sum()))
rec('Wyscout labels resolving to several project entities', int((WYC.n_ent > 1).sum()),
    'the register splits a shared label by country')
rec('Wyscout labels absent from the entity register', int((WYC.n_ent == 0).sum()))
cov = C.merge(WYC[['club', 'n_ent']], on='club', how='left')
rec('club-seasons whose label resolves to exactly one entity', int((cov.n_ent == 1).sum()))
rec('  as a share of all club-seasons', '%.2f%%' % (100.0 * (cov.n_ent == 1).mean()))

# ---------------------------------------------------------------- 3. the Transfermarkt side
P("\n=== 3. resolving the Transfermarkt side through club IDENTIFIERS ===")
TR = pd.read_csv(os.path.join(ROOT, 'Values_Transfers_Injuries', 'transfers.csv'),
                 encoding='utf-8-sig', low_memory=False,
                 usecols=['wyscout_id', 'date', 'from_club', 'from_club_id', 'to_club',
                          'to_club_id', 'is_loan'])
rec('Transfermarkt transfer rows', len(TR))
rec('  rows carrying both club identifiers',
    int((TR.from_club_id.notna() & TR.to_club_id.notna()).sum()))
T2E = dict(zip(TMW.tm_club_id.astype('Int64'), TMW.project_club_entity_id))
TRUST = dict(zip(TMW.tm_club_id.astype('Int64'), TMW.trust_level.astype(str)))
CAGREE = dict(zip(TMW.tm_club_id.astype('Int64'), TMW.country_agrees))
TR['f_e'] = TR.from_club_id.astype('Int64').map(T2E)
TR['t_e'] = TR.to_club_id.astype('Int64').map(T2E)
rec('  transfer rows whose SOURCE club id is mapped', int(TR.f_e.notna().sum()))
rec('  transfer rows whose DESTINATION club id is mapped', int(TR.t_e.notna().sum()))
rec('  transfer rows with both sides mapped', int((TR.f_e.notna() & TR.t_e.notna()).sum()))
rec('  distinct TM club ids appearing in transfers', TR.from_club_id.nunique())
rec('  of those, present in the crosswalk',
    int(pd.Series(sorted(set(TR.from_club_id.dropna().astype("Int64")))).isin(T2E).sum()))

# ---------------------------------------------------------------- 4. name normalisation, for comparison
P("\n=== 4. the name normalisation Stage 1 used, measured against the crosswalk ===")
def norm(s):
    if s is None or (isinstance(s, float) and np.isnan(s)): return ''
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii').lower()
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'[^a-z0-9 ]', ' ', s)
    toks = [t for t in s.split() if t not in {
        'fc', 'cf', 'sc', 'ac', 'cd', 'ad', 'sv', 'tsv', 'vfl', 'vfb', 'fk', 'nk', 'hk', 'ks',
        'as', 'ss', 'us', 'rc', 'sk', 'if', 'bk', 'ik', 'aif', 'club', 'de', 'futbol', 'calcio',
        'city', 'the', 'u21', 'u23', 'u19', 'ii', 'b', 'reserves', 'reserve', 'youth'}]
    return ' '.join(toks) if toks else re.sub(r'[^a-z0-9]', '', s)

WYC['n'] = WYC.club.map(norm)
coll = WYC.groupby('n').club.apply(list)
coll = coll[coll.map(len) > 1]
rec('Wyscout labels that COLLIDE under the Stage 1 normalisation', int(coll.map(len).sum()),
    '%s collision groups' % F(len(coll)))
ex = []
for n, labs in coll.items():
    ents = set()
    for l in labs: ents |= LAB.get(l, set())
    ex.append({'normalised': n, 'labels': ' | '.join(labs), 'n_labels': len(labs),
               'distinct_project_entities': len(ents),
               'genuinely_distinct_clubs': len(ents) > 1})
EX = pd.DataFrame(ex).sort_values('n_labels', ascending=False)
EX.to_csv(os.path.join(OUT, 'i02_normalisation_collisions.csv'), index=False, encoding='utf-8-sig')
rec('  collision groups that merge GENUINELY DIFFERENT clubs',
    int(EX.genuinely_distinct_clubs.sum()),
    'the register proves them distinct')
P("    worst cases:")
for r in EX.head(8).itertuples():
    P("      %-26s -> %s" % (r.normalised, r.labels[:92]))

# reserve / first team collapse, explicitly
res = WYC[WYC.club.str.contains(r'\b(II|B|U19|U21|U23|Reserves?)\b', case=False, regex=True,
                                na=False)]
rec('Wyscout labels that look like a reserve or youth side', len(res))
hit = 0
for r in res.itertuples():
    base = norm(re.sub(r'\b(II|B|U19|U21|U23|Reserves?)\b', '', r.club, flags=re.I))
    if base and base in set(WYC.n): hit += 1
rec('  of those, collapsing onto their own first team under normalisation', hit,
    'a reserve-side arrival would be credited to the first team')

# ---------------------------------------------------------------- 5. pseudo-clubs
P("\n=== 5. transfer-status pseudo-clubs ===")
PSE = TR.to_club.value_counts()
cand = [c for c in PSE.index[:400] if isinstance(c, str) and re.search(
    r'without club|retired|unknown|career break|ban|suspend|pension|ohne verein', c, re.I)]
rec('distinct pseudo-club labels found in the destination column', len(cand))
rec('transfer rows whose destination is a pseudo-club', int(PSE.reindex(cand).fillna(0).sum()))
P("    %s" % cand[:8])
ps_ids = sorted(set(TR.loc[TR.to_club.isin(cand), 'to_club_id'].dropna().astype('Int64')))
rec('  distinct TM club ids behind them', len(ps_ids), str(ps_ids[:8]))
rec('  of those appearing in the crosswalk', sum(1 for i in ps_ids if i in T2E),
    'a pseudo-club must never resolve to a real entity')

# ---------------------------------------------------------------- 6. arrival-level coverage
P("\n=== 6. what each approach can actually verify, on the arrival population ===")
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                    columns=['pid', 'wy_s', 'season_s', 'club_s', 'season_d', 'club_d', 'gap',
                             'stratum', 'in_primary_dataset', 'transfer_evidence', 'club_n_s',
                             'club_n_d'])
rec('arrivals in the saved table', len(A))
E1 = {k: (list(v)[0] if len(v) == 1 else None) for k, v in LAB.items()}
A['e_s'] = A.club_s.map(E1); A['e_d'] = A.club_d.map(E1)
rec('arrivals whose BOTH clubs resolve to a unique project entity',
    int((A.e_s.notna() & A.e_d.notna()).sum()))
TR['wy'] = TR.wyscout_id.astype('Int64').astype(str)
W2P = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                      columns=['wy', 'pid']).drop_duplicates()
TRp = TR.merge(W2P, on='wy', how='inner')
PAIR_ID = set(zip(TRp.pid, TRp.f_e.astype(str), TRp.t_e.astype(str)))
IN_ID = set(zip(TRp.pid, TRp.t_e.astype(str)))
A['verified_by_identifier'] = [(p, str(a), str(b)) in PAIR_ID
                               for p, a, b in zip(A.pid, A.e_s, A.e_d)]
A['arrival_on_record_by_identifier'] = [(p, str(b)) in IN_ID for p, b in zip(A.pid, A.e_d)]
rec('arrivals VERIFIED through club identifiers', int(A.verified_by_identifier.sum()),
    '%.1f%% of all arrivals' % (100.0 * A.verified_by_identifier.mean()))
rec('arrivals whose destination arrival is on record by identifier',
    int(A.arrival_on_record_by_identifier.sum()))
rec('arrivals VERIFIED by Stage 1 name normalisation',
    int((A.transfer_evidence == 'verified').sum()),
    '%.1f%%' % (100.0 * (A.transfer_evidence == 'verified').mean()))
both = A.verified_by_identifier & (A.transfer_evidence == 'verified')
rec('  agreed by both approaches', int(both.sum()))
rec('  name-only, not confirmed by identifier',
    int(((A.transfer_evidence == 'verified') & ~A.verified_by_identifier).sum()))
rec('  identifier-only, missed by names', int((A.verified_by_identifier
                                               & (A.transfer_evidence != 'verified')).sum()))
A[['pid', 'season_s', 'club_s', 'season_d', 'club_d', 'gap', 'transfer_evidence',
   'verified_by_identifier', 'arrival_on_record_by_identifier', 'e_s', 'e_d',
   'in_primary_dataset']].to_csv(os.path.join(OUT, 'i02_arrival_evidence.csv'), index=False,
                                 encoding='utf-8-sig')
P("\n  by transfer gap:")
for g in sorted(A.gap.unique())[:7]:
    s = A[A.gap == g]
    P("    gap %-2d  arrivals %8s   identifier-verified %6.2f%%   name-verified %6.2f%%"
      % (g, F(len(s)), 100 * s.verified_by_identifier.mean(),
         100 * (s.transfer_evidence == 'verified').mean()))

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i02_checks.csv'), index=False, encoding='utf-8-sig')
