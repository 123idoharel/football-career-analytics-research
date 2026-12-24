# -*- coding: utf-8 -*-
"""INVESTIGATION J02 (brief section 6 / D4) - the real explanation, with source evidence.

j01 established that only 37 duplicate (player, club) groups exist in the whole of Combined Data, in 35
files, and NONE in Argentina LPF 2024. So the 980 spells / 542,331 minutes / 27 competition-seasons
reported previously are not duplicate records.

What they are: club-seasons that span MORE THAN ONE COMPETITION. s06_club_seasons has grain
(player, season, club) and folds the competitions together, keeping one representative label, src_file
and in_scope flag while recording how many were folded in as n_comps. The previous comparison summed
those folded competitions under one label and read the difference as a discard.

This script proves that, names the second competition in every one of the 11 destination cases, and
measures the 900-minute condition against the valid in-scope record as the brief requires.

Writes investigation/out/j02_*.csv
"""
import os, re, sys, glob, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD   = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-62s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition)

# ---------------------------------------------------------------- 1. the true competition grain
P("\n=== 1. the club-season at TRUE competition grain ===")
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'))
rec('club-season rows, grain (player, season, club)', len(C))
rec('  spanning more than one competition', int((C.n_comps > 1).sum()),
    '%.2f%%' % (100.0 * (C.n_comps > 1).mean()))
rec('  spanning three or more', int((C.n_comps >= 3).sum()))
rec('  where the representative competition is in scope but others may not be',
    int(((C.n_comps > 1) & C.in_scope.astype(bool)).sum()))
P("\n  >> s06's in_scope flag belongs to the REPRESENTATIVE competition, so filtering s06 on it")
P("     does not isolate in-scope minutes. The spell layer s01 is the in-scope universe at true")
P("     competition grain, and is the correct basis.")
S = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                    columns=['pid', 'season', 'comp', 'club', 'minutes', 'matches', 'src_file'])
rec('in-scope spell rows, grain (player, season, competition, club)', len(S))
scope_club = S.groupby(['pid', 'season', 'club']).minutes.sum()
all_club = C.groupby(['pid', 'season', 'club']).minutes.sum()
cmp_ = pd.DataFrame({'all_competitions': all_club, 'in_scope_only': scope_club}).fillna(0)
cmp_['outside'] = cmp_.all_competitions - cmp_.in_scope_only
rec('club-seasons with no in-scope minutes at all', int((cmp_.in_scope_only <= 0.5).sum()),
    'entirely outside the approved scope - correctly absent from s01')
mixed = cmp_[(cmp_.in_scope_only > 0.5) & (cmp_.outside > 0.5)]
rec('club-seasons MIXING in-scope and out-of-scope competitions', len(mixed),
    'this is the set that matters')
rec('  their out-of-scope minutes', int(mixed.outside.sum()),
    'previously reported as 542,331 "discarded by the duplicate rule"')
rec('  their in-scope minutes', int(mixed.in_scope_only.sum()))
mixed.reset_index().to_csv(os.path.join(OUT, 'j02_mixed_scope_club_seasons.csv'),
                           index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 2. the 11 destination cases
P("\n=== 2. the 11 destination cases, with their second competition named ===")
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                    columns=['pid', 'wy_s', 'season_d', 'club_d', 'comp_d', 'minutes_d',
                             'in_primary_dataset'])
AD = A[A.in_primary_dataset].copy()
AD['kept'] = [scope_club.get((p, s, c), 0.0)
              for p, s, c in zip(AD.pid, AD.season_d, AD.club_d)]
short = AD[AD.kept < 900].copy()
rec('admitted arrivals whose IN-SCOPE destination minutes fall below 900', len(short), '')
# now read every competition that club-season actually spans, from the raw exports
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
def parse(fn):
    b = os.path.basename(fn)[:-4]
    m = pat2.match(b)
    if m: return m.group(1), 2000 + int(m.group(2))
    m = pat1.match(b)
    if m: return m.group(1), int(m.group(2))
    return None, None
want = set(zip(short.wy_s.astype(str), short.season_d.astype(int)))
hits = []
for f in sorted(glob.glob(os.path.join(CD, '*.csv'))):
    comp, yr = parse(f)
    if comp is None or yr is None: continue
    if not any(yr == y for _, y in want): continue
    try:
        d = pd.read_csv(f, encoding='utf-8-sig', low_memory=False,
                        usecols=lambda c: c in ('Wyscout id', 'Player', 'Team', 'Competition',
                                                'Matches played', 'Minutes played'))
    except Exception:
        continue
    if 'Wyscout id' not in d.columns: continue
    d['wys'] = d['Wyscout id'].astype('Int64').astype(str)
    sub = d[d.wys.isin({w for w, y in want if y == yr})]
    for r in sub.itertuples():
        hits.append({'wy': r.wys, 'season': yr, 'file_competition': comp,
                     'export_competition': getattr(r, 'Competition', None),
                     'club': r.Team, 'matches': getattr(r, '_4', None) or r._asdict().get(
                         'Matches played'), 'minutes': r._asdict().get('Minutes played'),
                     'in_scope': comp in SCOPE, 'file': os.path.basename(f)})
H = pd.DataFrame(hits)
if len(H):
    H['minutes'] = pd.to_numeric(H.minutes, errors='coerce')
    H.to_csv(os.path.join(OUT, 'j02_eleven_cases_source_rows.csv'), index=False,
             encoding='utf-8-sig')
    key = dict(zip(short.wy_s.astype(str), short.club_d))
    P("\n  every source row for these players, at the destination club:")
    for w, cl in key.items():
        s = H[(H.wy == w) & (H.club == cl)]
        if not len(s):
            s = H[H.wy == w]
        P("    --- wyscout %s at %s ---" % (w, cl))
        P(s[['file_competition', 'export_competition', 'club', 'minutes', 'in_scope', 'file']]
          .to_string(index=False))
    P("\n  summary by competition:")
    g = H.groupby(['file_competition', 'in_scope']).agg(rows=('wy', 'size'),
                                                        minutes=('minutes', 'sum'))
    P(g.to_string())

# ---------------------------------------------------------------- 3. the 900 condition, re-evaluated
P("\n=== 3. the 900-minute condition against the valid in-scope record ===")
rec('admitted observations', len(AD))
rec('  reaching 900 on the in-scope record alone', int((AD.kept >= 900).sum()),
    '%.2f%%' % (100.0 * (AD.kept >= 900).mean()))
rec('  reaching 900 only when out-of-scope minutes are added', int((AD.kept < 900).sum()),
    'the brief says these must not be retained on unverified sums')
rec('  distinct players among them', short.pid.nunique())
short[['pid', 'wy_s', 'season_d', 'club_d', 'comp_d', 'minutes_d', 'kept']].to_csv(
    os.path.join(OUT, 'j02_eleven_cases.csv'), index=False, encoding='utf-8-sig')
P("\n%s" % short[['pid', 'wy_s', 'season_d', 'club_d', 'comp_d', 'minutes_d', 'kept']]
  .to_string(index=False))

# ---------------------------------------------------------------- 4. the 37 genuine duplicates
P("\n=== 4. the 37 genuine duplicate (player, club) groups ===")
f = os.path.join(OUT, 'j01_source_duplicates.csv')
if os.path.exists(f):
    D = pd.read_csv(f, encoding='utf-8-sig')
    rec('files holding a duplicate', len(D))
    rec('  of those, in an approved competition', int(D.in_scope.sum()))
    rec('  duplicate groups in approved competitions',
        int(D[D.in_scope].duplicate_player_team_groups.sum()))
    rec('  duplicate groups outside the scope',
        int(D[~D.in_scope].duplicate_player_team_groups.sum()))
    # inspect one in scope
    row = D[D.in_scope].iloc[0]
    dd = pd.read_csv(os.path.join(CD, row.file), encoding='utf-8-sig', low_memory=False)
    g = dd.groupby(['Wyscout id', 'Team']).size()
    w, t = g[g > 1].index[0]
    cols = [c for c in ('Player', 'Wyscout id', 'Team', 'Competition', 'Position',
                        'Primary position', 'Matches played', 'Minutes played', 'Goals',
                        'Assists', 'Age') if c in dd.columns]
    P("\n  a representative in-scope duplicate, from %s:" % row.file)
    P(dd[(dd['Wyscout id'] == w) & (dd.Team == t)][cols].to_string(index=False))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'j02_checks.csv'), index=False, encoding='utf-8-sig')
