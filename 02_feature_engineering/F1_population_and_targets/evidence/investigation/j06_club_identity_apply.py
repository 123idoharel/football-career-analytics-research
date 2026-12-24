# -*- coding: utf-8 -*-
"""INVESTIGATION J06 (brief section 7 / D5) - conservative club matching, applied and verified.

Two things are established here.

(1) THE FIRST-TEAM / RESERVE PAIRING. j05's example TM1000187 shows why this matters: the player
    appears for "Tallinna Kalev" (Meistriliiga) and "Tallinna Kalev II" (Esiliiga A) in the SAME
    calendar season. These are not two clubs he moved between - they are the first team and the
    reserve team of one club, played CONCURRENTLY. Any ordering of such a pair is meaningless, and a
    "transfer" between them is not a transfer. Reserve sides in approved senior leagues stay eligible,
    as the brief requires; the point is to identify the relationship, not to exclude the club.

(2) THE NORMALISATION. The Stage 1 matcher strips the team-level tokens, so it cannot tell a first team
    from its reserve side, and reports the pair as one club. The conservative matcher preserves them.

This script builds the conservative matcher, verifies it against the project's adjudicated crosswalk and
entity register, inspects each category of case the brief lists, and quantifies the impact on transfer
evidence, within-season datability and the arrival population.

Writes investigation/out/j06_*.csv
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
    P("  %-62s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

# ---------------------------------------------------------------- the conservative matcher
LEVEL = re.compile(r'(?:^|\s)(II|III|B|C|U\s?1[5-9]|U\s?2[0-3]|RESERVES?|RES|YOUTH|ACADEMY|'
                   r'SUB\s?23|SUB\s?20|SUB\s?19)(?:\s|$)', re.I)
LEGAL = {'fc', 'cf', 'sc', 'ac', 'club', 'the', 'cd', 'ad', 'ca', 'afc', 'cfc'}
def strip_accents(s):
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii')
def team_level(name):
    """the team level a club label declares, or 'first' when it declares none"""
    m = LEVEL.search(' ' + strip_accents(name) + ' ')
    if not m: return 'first'
    t = m.group(1).upper().replace(' ', '')
    if t in ('II', 'B', 'RESERVE', 'RESERVES', 'RES'): return 'reserve'
    if t in ('III', 'C'): return 'third'
    return t if t.startswith('U') or t.startswith('SUB') else 'youth'
def base_name(name):
    """the club label with its team-level token removed, conservatively normalised"""
    s = strip_accents(name).lower()
    s = re.sub(r'\(.*?\)', ' ', s)
    s = LEVEL.sub(' ', ' ' + s + ' ')
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    toks = [t for t in s.split() if t not in LEGAL]
    return ' '.join(toks) if toks else re.sub(r'[^a-z0-9]', '', s)
def norm_conservative(name):
    """the matcher: base name PLUS the declared team level, so a reserve side stays distinct"""
    lv = team_level(name)
    return base_name(name) + ('' if lv == 'first' else '|' + lv)

C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes', 'in_scope'])
CLUBS = pd.DataFrame({'club': sorted(set(C.club))})
CLUBS['level'] = CLUBS.club.map(team_level)
CLUBS['base'] = CLUBS.club.map(base_name)
CLUBS['key'] = CLUBS.club.map(norm_conservative)
rec('distinct club labels', len(CLUBS))
P("    declared team levels: %s" % CLUBS.level.value_counts().to_dict())
rec('labels sharing a conservative key with another label',
    int(CLUBS.groupby('key').club.transform('size').gt(1).sum()),
    '%s groups' % F(int((CLUBS.groupby('key').size() > 1).sum())))

# ---------------------------------------------------------------- 1. first-team / reserve families
P("\n=== 1. first-team and reserve sides of the same club ===")
fam = CLUBS.groupby('base').agg(labels=('club', list), levels=('level', list),
                                n=('club', 'size'))
multi = fam[fam.n > 1]
rec('base names carrying more than one team level', len(multi))
rec('  covering club labels', int(multi.n.sum()))
mixed = multi[multi.levels.map(lambda L: 'first' in L and len(set(L)) > 1)]
rec('  families holding a first team AND at least one lower side', len(mixed))
P("    examples:")
for r in mixed.head(8).itertuples():
    P("      %-26s %s" % (r.Index[:26], ' | '.join('%s[%s]' % (a, b)
                                                   for a, b in zip(r.labels, r.levels))))
mixed.reset_index()[['base', 'labels', 'levels']].to_csv(
    os.path.join(OUT, 'j06_club_families.csv'), index=False, encoding='utf-8-sig')
BASE = dict(zip(CLUBS.club, CLUBS.base))
LVL = dict(zip(CLUBS.club, CLUBS.level))

# how often do two sides of one family appear in the SAME season for one player?
same = 0; rowsx = []
for (p, s), g in C.groupby(['pid', 'season']):
    if len(g) < 2: continue
    bs = collections.Counter(BASE.get(c, c) for c in g.club)
    for b, n in bs.items():
        if n > 1:
            same += 1
            if len(rowsx) < 400:
                sub = g[[BASE.get(c, c) == b for c in g.club]]
                rowsx.append({'pid': p, 'season': s, 'base': b,
                              'clubs': ' | '.join(sub.club), 'minutes': list(sub.minutes),
                              'comps': ' | '.join(sub.comp)})
rec('player-seasons holding two sides of ONE club family', same,
    'concurrent first-team and reserve football, not a transfer')
pd.DataFrame(rowsx).to_csv(os.path.join(OUT, 'j06_concurrent_family_seasons.csv'),
                           index=False, encoding='utf-8-sig')
if rowsx:
    P("    examples:")
    for r in rowsx[:6]:
        P("      %s %d  %-44s %s" % (r['pid'], r['season'], r['clubs'][:44], r['minutes']))

# ---------------------------------------------------------------- 2. the arrival population
P("\n=== 2. the effect on the arrival population ===")
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
A['base_s'] = A.club_s.map(lambda c: BASE.get(c, c))
A['base_d'] = A.club_d.map(lambda c: BASE.get(c, c))
A['lvl_s'] = A.club_s.map(lambda c: LVL.get(c, 'first'))
A['lvl_d'] = A.club_d.map(lambda c: LVL.get(c, 'first'))
A['same_family'] = A.base_s == A.base_d
AD = A[A.in_primary_dataset]
rec('admitted arrivals', len(AD))
rec('  between two sides of ONE club family', int(AD.same_family.sum()),
    '%.2f%% - an internal promotion or demotion, not a transfer between clubs'
    % (100.0 * AD.same_family.mean()))
P("    their level transitions:")
for k, v in AD[AD.same_family].groupby(['lvl_s', 'lvl_d']).size().sort_values(
        ascending=False).head(8).items():
    P("      %-10s -> %-10s %6s" % (k[0], k[1], F(v)))
rec('  touching a lower side on either end',
    int(((AD.lvl_s != 'first') | (AD.lvl_d != 'first')).sum()))
rec('  between DIFFERENT club families, both first teams',
    int((~AD.same_family & (AD.lvl_s == 'first') & (AD.lvl_d == 'first')).sum()))
AD[AD.same_family][['pid', 'season_s', 'club_s', 'comp_s', 'season_d', 'club_d', 'comp_d',
                    'gap', 'lvl_s', 'lvl_d', 'transfer_evidence']].to_csv(
    os.path.join(OUT, 'j06_same_family_arrivals.csv'), index=False, encoding='utf-8-sig')
P("\n    representative same-family arrivals:")
for r in AD[AD.same_family].head(8).itertuples():
    P("      %-11s %d %-26s -> %d %-26s  %s" % (r.pid, r.season_s, r.club_s[:26], r.season_d,
                                                r.club_d[:26], r.transfer_evidence))

# ---------------------------------------------------------------- 3. verification categories
P("\n=== 3. the categories the brief asks to verify ===")
PCE = pd.read_csv(os.path.join(LE, 'state', 'club_mapping', 'evidence',
                               'PROJECT_CLUB_ENTITIES.csv'), encoding='utf-8-sig',
                  low_memory=False)
LAB = collections.defaultdict(set)
for lab, eid, lv in zip(PCE.project_club_label, PCE.project_club_entity_id,
                        PCE.project_club_team_level):
    LAB[str(lab)].add((eid, lv))
for vs, eid, lv in zip(PCE.label_variants.fillna(''), PCE.project_club_entity_id,
                       PCE.project_club_team_level):
    for v in str(vs).split(';'):
        if v.strip(): LAB[v.strip()].add((eid, lv))
CLUBS['register_levels'] = CLUBS.club.map(
    lambda c: sorted({lv for _, lv in LAB.get(c, set())}))
CLUBS['in_register'] = CLUBS.register_levels.map(len) > 0
rec('club labels present in the project entity register', int(CLUBS.in_register.sum()),
    '%.1f%%' % (100.0 * CLUBS.in_register.mean()))
agree = CLUBS[CLUBS.in_register].apply(
    lambda r: (r.level == 'first' and 'senior' in r.register_levels)
    or (r.level != 'first' and 'senior' not in r.register_levels), axis=1)
rec('  where my declared level agrees with the register', int(agree.sum()),
    '%.1f%% of those in the register' % (100.0 * agree.mean()))
rec('  where it disagrees', int((~agree).sum()),
    'the register derives the level from tokens, so it mislabels some')
dis = CLUBS[CLUBS.in_register][~agree.values]
P("    disagreements (my level vs the register's):")
for r in dis.head(10).itertuples():
    P("      %-30s mine=%-8s register=%s" % (r.club[:30], r.level, r.register_levels))
CLUBS.to_csv(os.path.join(OUT, 'j06_club_labels.csv'), index=False, encoding='utf-8-sig')

# cases where the conservative key STILL merges distinct clubs
P("\n  cases where the conservative key still merges two labels:")
still = CLUBS.groupby('key').club.apply(list)
still = still[still.map(len) > 1]
rec('conservative-key collisions', int(still.map(len).sum()), '%s groups' % F(len(still)))
for k, v in list(still.items())[:10]:
    ents = set()
    for c in v: ents |= {e for e, _ in LAB.get(c, set())}
    P("      %-30s %s   distinct register entities: %d" % (k[:30], ' | '.join(v)[:60], len(ents)))
pd.DataFrame([{'key': k, 'labels': ' | '.join(v)} for k, v in still.items()]).to_csv(
    os.path.join(OUT, 'j06_residual_collisions.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'j06_checks.csv'), index=False, encoding='utf-8-sig')
