# -*- coding: utf-8 -*-
"""INVESTIGATION 9 - the remaining published destination figures, and the ordering dependence.

i08 reproduced the published gap-1 count exactly at 110,448, but at the "both competitions in scope"
step rather than the "starting population" step its prose names. Three published figures remain:
105,855 / 92,537 / 13,318. The brief forbids adjusting rules to reproduce 105,855, so this script
tests only the conditions the methodology ALREADY states, and reports whether any ordering of them
yields those numbers.

It also measures how much of the arrival set depends on the within-season ORDERING, which i08 showed is
not a detail: alphabetical and date-first ordering of a multi-club season produce different adjacent
pairs, and therefore partly different arrivals.

Writes investigation/out/i09_*.csv
"""
import os, sys, json, itertools, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    tag = '' if pub is None else '[published %s%s]' % (
        F(pub), '' if pub == got else '  DIFF %+d' % (got - pub))
    P("  %-56s %10s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, tag, note))

YOUTH = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'),
                        encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes', 'in_scope'])
S = C[~C.comp.isin(YOUTH)].copy()
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'pos'])
ELS = set(zip(E.pid, E.season))

def pairs(df, order):
    df = df.sort_values(['pid', 'season'] + order).reset_index(drop=True)
    df = df.assign(k=df.groupby('pid').cumcount())
    b = df.copy(); b['k'] = b.k - 1
    p = df.merge(b, on=['pid', 'k'], suffixes=('_s', '_d'))
    p = p[p.club_s != p.club_d].copy()
    p['gap'] = p.season_d - p.season_s
    return p

p = pairs(S, ['club', 'comp'])
q = p[(p.minutes_d >= 900) & p.in_scope_d.astype(bool) & p.in_scope_s.astype(bool)].copy()
q['src_eligible'] = [(a, b) in ELS for a, b in zip(q.pid, q.season_s)]
q['dst_eligible'] = [(a, b) in ELS for a, b in zip(q.pid, q.season_d)]

P("\n=== do the stated conditions ever yield 105,855 / 92,537 / 13,318? ===")
rec('both in scope, destination >= 900', len(q), 113744)
rec('  gap <= 1', int((q.gap <= 1).sum()), 105855)
sub = q[q.src_eligible]
rec('  + eligible SOURCE player-season', len(sub))
rec('    gap <= 1', int((sub.gap <= 1).sum()), 105855)
rec('      gap 1', int((sub.gap == 1).sum()), 92537)
rec('      gap 0', int((sub.gap == 0).sum()), 13318)
sub2 = q[q.src_eligible & q.dst_eligible]
rec('  + eligible source AND destination player-season', len(sub2))
rec('    gap <= 1', int((sub2.gap <= 1).sum()), 105855)
rec('      gap 1', int((sub2.gap == 1).sum()), 92537)
rec('      gap 0', int((sub2.gap == 0).sum()), 13318)
sub3 = q[q.dst_eligible]
rec('  + eligible DESTINATION player-season only', len(sub3))
rec('    gap <= 1', int((sub3.gap <= 1).sum()), 105855)
rec('      gap 1', int((sub3.gap == 1).sum()), 92537)
rec('      gap 0', int((sub3.gap == 0).sum()), 13318)

# ---------------------------------------------------------------- ordering dependence
P("\n=== how much of the arrival set depends on the within-season ordering? ===")
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                    columns=['pid', 'season_s', 'club_s', 'season_d', 'club_d', 'gap',
                             'src_order_inferred', 'dst_order_inferred', 'in_primary_dataset'])
alpha = set(zip(q.pid, q.season_s, q.club_s, q.season_d, q.club_d))
dated = set(zip(A.pid, A.season_s, A.club_s, A.season_d, A.club_d))
rec('arrivals produced by BOTH orderings', len(alpha & dated))
rec('  only by alphabetical ordering (the published chain)', len(alpha - dated))
rec('  only by date-first ordering (Stage 1)', len(dated - alpha))
rec('share of the Stage 1 arrival set that both orderings agree on',
    '%.1f%%' % (100.0 * len(alpha & dated) / len(dated)))
# the reverse-direction pairs: the same two clubs, swapped
rev = {(a, b, d, c, e) for a, b, c, d, e in alpha}   # swap club_s/season_d positions
swapped = {(p_, ss, cs, sd, cd) for p_, ss, cs, sd, cd in dated
           if (p_, ss, cd, sd, cs) in alpha}
rec('Stage 1 arrivals whose two clubs appear REVERSED under alphabetical ordering', len(swapped),
    None, 'the same transition, opposite direction')
rec('  of those, admitted to the datasets',
    int(A[A.in_primary_dataset].apply(
        lambda r: (r.pid, r.season_s, r.club_s, r.season_d, r.club_d) in swapped, axis=1).sum()))
AM = A[A.in_primary_dataset]
rec('admitted arrivals whose sequence used the minutes fallback at either end',
    int((AM.src_order_inferred | AM.dst_order_inferred).sum()), None,
    '%.1f%% of the admitted population'
    % (100.0 * (AM.src_order_inferred | AM.dst_order_inferred).mean()))
rec('  at the SOURCE end', int(AM.src_order_inferred.sum()))
rec('  at the DESTINATION end', int(AM.dst_order_inferred.sum()))
P("\n  by stratum:")
for g in (0, 1):
    s = AM[AM.gap == g]
    rec('    gap %d admitted, sequence inferred at either end' % g,
        int((s.src_order_inferred | s.dst_order_inferred).sum()), None,
        '%.1f%% of %s' % (100.0 * (s.src_order_inferred | s.dst_order_inferred).mean(), F(len(s))))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i09_checks.csv'), index=False, encoding='utf-8-sig')
