# -*- coding: utf-8 -*-
"""INVESTIGATION 8 (brief sections 5, 7, 10) - the destination ladder rebuilt, every step attributed.

The published chain and the Stage 1 chain apply the same conditions in a DIFFERENT ORDER, which is why
their intermediate counts disagree while their endpoints nearly agree:

  published   starting (destination in scope, >=900) 138,082  ->  + source in scope 113,744
                                                                 ->  gap<=1 105,855
  Stage 1     all distinct club transitions          ...      ->  >=900, then BOTH in scope 138,144
                                                                 ->  gap<=1 125,719 -> eligible 101,284

This script rebuilds the ladder from the club-season layer once, then reports every step under both
orderings and both pair constructions, so each gap between the two chains is attributed to a named
condition rather than inferred. It also produces the positional distributions section 10 asks for, on
identical populations.

Writes investigation/out/i08_*.csv
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    v = F(got) if isinstance(got, (int, np.integer)) else got
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    tag = ''
    if pub is not None:
        tag = '[published %s%s]' % (F(pub), '' if pub == got else '  DIFF %+d' % (got - pub))
    P("  %-58s %10s %s %s" % (name, v, tag, note))

YOUTH = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'),
                        encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes', 'in_scope', 'fmt'])
rec('club-seasons in the club history', len(C))
S = C[~C.comp.isin(YOUTH)].copy()
rec('  senior club-seasons', len(S))

# the Stage 1 grain: one row per (player, season, club), minutes summed over competitions
G = S.groupby(['pid', 'season', 'club'], as_index=False).agg(
    minutes=('minutes', 'sum'), in_scope=('in_scope', 'max'), comp=('comp', 'first'),
    fmt=('fmt', 'first'))
rec('  collapsed to one row per (player, season, club)', len(G),
    None, 'the grain Stage 1 builds arrivals on')

def pairs(df, order):
    df = df.sort_values(['pid', 'season'] + order).reset_index(drop=True)
    df = df.assign(k=df.groupby('pid').cumcount())
    b = df.copy(); b['k'] = b.k - 1
    p = df.merge(b, on=['pid', 'k'], suffixes=('_s', '_d'))
    p = p[p.club_s != p.club_d].copy()
    p['gap'] = p.season_d - p.season_s
    return p

PUBGAP = {0: 15825, 1: 110448, 2: 8030, 3: 2143, 4: 911, 5: 725}
for lab, df, order in (('per (season, club), alphabetical', G, ['club']),
                       ('per (season, club, competition), alphabetical', S, ['club', 'comp'])):
    P("\n=== pair construction: %s ===" % lab)
    p = pairs(df, order)
    rec('all distinct club transitions', len(p))
    q = p[(p.minutes_d >= 900) & p.in_scope_d.astype(bool)]
    rec('  destination in scope AND >= 900 minutes', len(q), 138082)
    gd = q.gap.clip(upper=5).value_counts().sort_index().to_dict()
    P("      gap distribution %s" % gd)
    P("      published        %s" % PUBGAP)
    for g in (0, 1):
        rec('      gap %d' % g, int(gd.get(g, 0)), PUBGAP[g])
    r = q[q.in_scope_s.astype(bool)]
    rec('  and the source also in scope', len(r), 113744)
    rec('    of those, gap <= 1', int((r.gap <= 1).sum()), 105855)
    rec('      within-season (gap 0)', int((r.gap == 0).sum()), 13318)
    rec('      cross-season (gap 1)', int((r.gap == 1).sum()), 92537)

# ---------------------------------------------------------------- the attribution
P("\n=== where the two chains diverge ===")
p = pairs(G, ['club'])
q = p[(p.minutes_d >= 900) & p.in_scope_d.astype(bool)]
rec('destination in scope and >= 900', len(q), 138082)
rec('  source NOT in scope', int((~q.in_scope_s.astype(bool)).sum()),
    138082 - 113744, 'the published chain drops these')
rec('  source in scope', int(q.in_scope_s.astype(bool).sum()), 113744)
# Stage 1 applied >=900 BEFORE any scope test, so an out-of-scope destination survived to the
# both-in-scope step; the published chain had already removed it
q2 = p[p.minutes_d >= 900]
rec('Stage 1 ordering: >= 900 first, any scope', len(q2))
rec('  then both in scope', int((q2.in_scope_s.astype(bool)
                                & q2.in_scope_d.astype(bool)).sum()), 113744,
    'identical set, reached in the other order')
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                    columns=['pid', 'season_s', 'club_s', 'season_d', 'club_d', 'gap',
                             'in_scope_s', 'in_scope_d', 'minutes_d', 'src_season_eligible',
                             'within_season_datable', 'in_primary_dataset'])
rec('rows in the SAVED Stage 1 arrival table', len(A))
rec('  all with both competitions in scope',
    int((A.in_scope_s.astype(bool) & A.in_scope_d.astype(bool)).sum()), None,
    'the saved table is already scope-filtered')
here = set(zip(A.pid, A.season_s, A.club_s, A.season_d, A.club_d))
there = set(zip(q[q.in_scope_s.astype(bool)].pid, q[q.in_scope_s.astype(bool)].season_s,
                q[q.in_scope_s.astype(bool)].club_s, q[q.in_scope_s.astype(bool)].season_d,
                q[q.in_scope_s.astype(bool)].club_d))
rec('arrivals in BOTH the saved table and this rebuild', len(here & there))
rec('  in the saved table only', len(here - there))
rec('  in this rebuild only', len(there - here))

# ---------------------------------------------------------------- positional distributions
P("\n=== positional distributions on identical populations (brief section 10) ===")
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'pos'])
POS = dict(zip(zip(E.pid, E.season), E.pos))
def dist(sub, lab, pub=None):
    pp = [POS.get((p, s)) for p, s in zip(sub.pid, sub.season_s)]
    c = collections.Counter([x for x in pp if x])
    tot = sum(c.values())
    P("  %-46s GK %6s  DEF %7s  MID %7s  FWD %7s  total %8s%s"
      % (lab, F(c.get('GK', 0)), F(c.get('DEF', 0)), F(c.get('MID', 0)), F(c.get('FWD', 0)),
         F(tot), '' if pub is None else '   [published total %s]' % F(pub)))
    CH.append({'step': 'position distribution: %s' % lab, 'observed': tot, 'published': pub,
               'note': json.dumps({k: int(v) for k, v in c.items()})})
    return c
P("  [section F.4 reports GK 9,613 / DEF 44,387 / MID 42,146 / FWD 29,571, total 125,717]")
dist(A[A.gap <= 1], 'saved table, gap <= 1 (reading B, no eligibility)', 125719)
dist(A[(A.gap <= 1) & A.src_season_eligible], 'and an eligible source season', None)
dist(A[A.in_primary_dataset], 'admitted to the datasets (reading A)', 101284)
dist(A[(A.gap <= 1) & A.src_season_eligible & (A.gap == 1)], 'cross-season only', None)
dist(A[(A.gap <= 1) & A.src_season_eligible & (A.gap == 0)], 'within-season only', None)
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i08_checks.csv'), index=False, encoding='utf-8-sig')
