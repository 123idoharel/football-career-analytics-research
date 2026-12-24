# -*- coding: utf-8 -*-
"""INVESTIGATION J03 (brief section 6 / D4) - every competition pair a club-season spans.

j02 showed the 11 destination cases come from club-seasons spanning two competitions, one in the
approved scope and one outside it, and that Argentina's two 2024 exports are genuinely different
tournaments (the LPF file carries up to 27 league rounds, the Copa file up to 14 cup games, and no
player's figures are identical between them).

This script enumerates every such pair across the whole dataset and tests, pair by pair, whether one
export's record is contained in the other's - the test that separates a genuine second tournament from
an alternative export of the same one.

Writes investigation/out/j03_*.csv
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
    P("  %-60s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition)
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
def parse(fn):
    b = os.path.basename(fn)[:-4]
    m = pat2.match(b)
    if m: return m.group(1), 2000 + int(m.group(2))
    m = pat1.match(b)
    if m: return m.group(1), int(m.group(2))
    return None, None

# ---------------------------------------------------------------- read every export at true grain
P("\n=== reading every export at (player, club, competition, season) grain ===")
frames = []
for f in sorted(glob.glob(os.path.join(CD, '*.csv'))):
    comp, yr = parse(f)
    if comp is None: continue
    try:
        d = pd.read_csv(f, encoding='utf-8-sig', low_memory=False,
                        usecols=lambda c: c in ('Wyscout id', 'Team', 'Competition',
                                                'Matches played', 'Minutes played'))
    except Exception:
        continue
    if 'Wyscout id' not in d.columns or 'Team' not in d.columns: continue
    d = d.rename(columns={'Wyscout id': 'wy', 'Team': 'club', 'Competition': 'export_comp',
                          'Matches played': 'matches', 'Minutes played': 'minutes'})
    d['comp'] = comp; d['season'] = yr; d['in_scope'] = comp in SCOPE
    frames.append(d[['wy', 'club', 'comp', 'season', 'in_scope', 'matches', 'minutes',
                     'export_comp']])
X = pd.concat(frames, ignore_index=True)
X['wy'] = X.wy.astype('Int64').astype(str)
X['minutes'] = pd.to_numeric(X.minutes, errors='coerce').fillna(0.0)
X['matches'] = pd.to_numeric(X.matches, errors='coerce').fillna(0.0)
rec('source rows', len(X))
rec('distinct (player, club, season)', X.groupby(['wy', 'club', 'season']).ngroups)

# club-seasons spanning more than one competition
g = X.groupby(['wy', 'club', 'season']).comp.nunique()
multi = g[g > 1]
rec('club-seasons spanning more than one competition', len(multi))
M = X.set_index(['wy', 'club', 'season']).loc[multi.index].reset_index()
rec('  their source rows', len(M))

# enumerate the pairs
pairs = (M.sort_values('comp').groupby(['wy', 'club', 'season']).comp
         .apply(lambda s: ' + '.join(sorted(set(s)))))
PC = pairs.value_counts().rename('club_seasons').to_frame().reset_index()
PC.columns = ['competition_pair', 'club_seasons']
def scopes(p):
    cs = p.split(' + ')
    return ', '.join('%s[%s]' % (c, 'IN' if c in SCOPE else 'OUT') for c in cs)
PC['scope'] = PC.competition_pair.map(scopes)
PC['both_in_scope'] = PC.competition_pair.map(
    lambda p: all(c in SCOPE for c in p.split(' + ')))
PC['one_in_scope'] = PC.competition_pair.map(
    lambda p: sum(c in SCOPE for c in p.split(' + ')) == 1)
PC.to_csv(os.path.join(OUT, 'j03_competition_pairs.csv'), index=False, encoding='utf-8-sig')
P("\n  every competition pair a club-season spans:")
P(PC.head(30).to_string(index=False))
rec('pairs where BOTH competitions are in scope', int(PC[PC.both_in_scope].club_seasons.sum()))
rec('pairs where exactly ONE is in scope', int(PC[PC.one_in_scope].club_seasons.sum()))
rec('pairs where NEITHER is in scope',
    int(PC[~PC.both_in_scope & ~PC.one_in_scope].club_seasons.sum()))

# ---------------------------------------------------------------- containment test, pair by pair
P("\n=== containment test: is one export's record inside the other's? ===")
res = []
for pair in PC.competition_pair.head(20):
    cs = pair.split(' + ')
    if len(cs) != 2: continue
    a, b = cs
    sub = M[M.comp.isin(cs)]
    pv = sub.pivot_table(index=['wy', 'club', 'season'], columns='comp',
                         values=['matches', 'minutes'], aggfunc='first')
    pv = pv.dropna()
    if not len(pv): continue
    ma, mb = pv[('minutes', a)], pv[('minutes', b)]
    ka, kb = pv[('matches', a)], pv[('matches', b)]
    res.append({'pair': pair, 'club_seasons': len(pv),
                'identical_minutes': int((ma == mb).sum()),
                'a_strictly_larger': int((ma > mb).sum()),
                'b_strictly_larger': int((mb > ma).sum()),
                'max_matches_a': float(ka.max()), 'max_matches_b': float(kb.max()),
                'median_minutes_a': float(ma.median()), 'median_minutes_b': float(mb.median()),
                'a_in_scope': a in SCOPE, 'b_in_scope': b in SCOPE})
R = pd.DataFrame(res)
if len(R):
    R.to_csv(os.path.join(OUT, 'j03_containment.csv'), index=False, encoding='utf-8-sig')
    P(R.to_string(index=False))
    P("\n  reading: identical minutes would indicate the SAME tournament exported twice.")
    rec('pairs with any identical-minute club-season', int((R.identical_minutes > 0).sum()))
    rec('pairs where the two records never coincide', int((R.identical_minutes == 0).sum()),
        'different match counts => genuinely different tournaments')

# ---------------------------------------------------------------- the effect on the scope universe
P("\n=== what this means for the approved scope ===")
mix = M.groupby(['wy', 'club', 'season']).in_scope.agg(['any', 'all'])
rec('mixed club-seasons where only some competitions are in scope',
    int((mix['any'] & ~mix['all']).sum()))
sel = mix[(mix['any']) & (~mix['all'])].index
MM = M.set_index(['wy', 'club', 'season']).loc[sel].reset_index()
rec('  in-scope minutes in those club-seasons', int(MM[MM.in_scope].minutes.sum()))
rec('  OUT-of-scope minutes in those club-seasons', int(MM[~MM.in_scope].minutes.sum()),
    'must not count toward any approved condition')
P("\n  the out-of-scope competitions involved:")
for k, v in MM[~MM.in_scope].groupby('comp').minutes.agg(['size', 'sum']).sort_values(
        'sum', ascending=False).head(12).iterrows():
    P("      %-40s %5s rows  %9s minutes" % (k, F(v['size']), F(int(v['sum']))))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'j03_checks.csv'), index=False, encoding='utf-8-sig')
