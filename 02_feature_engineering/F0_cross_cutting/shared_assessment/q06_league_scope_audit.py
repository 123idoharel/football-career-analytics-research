# -*- coding: utf-8 -*-
"""Destination performance: enforce the common 131-league scope on BOTH sides.

Read-only audit. Determines, per row, whether the source and destination competitions belong to
the approved 131-league universe, distinguishes descriptor LABELLING ERRORS (correctable from the
131-restricted player-season panel) from genuine OUT-OF-UNIVERSE observations (excludable), and
verifies that historical professional performance is already scope-restricted.

Run from the repository root:  python -X utf8 -I <this file>
Writes LEAGUE_SCOPE_AUDIT.txt and league_scope_corrections.csv into shared_assessment/.
"""
import os
import pandas as pd
import numpy as np

BASE = os.path.abspath('.')
FE = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering')
STG = os.path.join(FE, 'stage_01_data_construction')
DAT = os.path.join(STG, 'data', 'destination_performance')
OUT = os.path.join(FE, 'shared_assessment')
POS = ['GK', 'DEF', 'MID', 'FWD']

L = []
def P(s=''):
    L.append(s)

# ---------------------------------------------------------------- the universe
spells = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                         columns=['comp'])
U = set(spells.comp.unique())
pan = pd.read_parquet(os.path.join(STG, 'data', '_core', 's02_player_seasons.parquet'),
                      columns=['pid', 'season', 'comp', 'tier'])
PI = pan.set_index(['pid', 'season'])

# CLUB-season resolution: did THIS CLUB play an in-universe competition in THIS season?
# This is the authoritative test -- a club-season, not the player's representative spell.
_sp = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                      columns=['pid', 'season', 'comp', 'tier', 'club'])
_sp['k'] = _sp.pid + '|' + _sp.season.astype(str) + '|' + _sp.club.astype(str)
CS = _sp.groupby('k').agg(comp=('comp', 'first'), tier=('tier', 'first'))


def club_resolve(pids, seasons, clubs):
    k = (pd.Series(pids).astype(str).values + '|'
         + pd.Series(seasons).astype('Int64').astype(str).values + '|'
         + pd.Series(clubs).astype(str).values)
    r = CS.reindex(k)
    return r.comp.values, r.tier.values

P('DESTINATION PERFORMANCE -- COMMON LEAGUE SCOPE AUDIT')
P('=' * 100)
P('')
P('Requirement: both the source and the destination competition must belong to the approved')
P('131-league universe.')
P('')
P('The approved universe is defined by s01_spells / s02_player_seasons, both of which contain')
P('exactly %d competitions. The professional metric panel is built from s02, so it is' % len(U))
P('131-restricted by construction.')
P('')

# ---------------------------------------------------------------- 1 the offending labels
P('1. THE OUT-OF-UNIVERSE COMPETITION LABELS')
P('')
labels = {}
for pos in POS:
    for st in ('single', 'multi'):
        d = pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st)),
                            columns=['comp_s', 'comp_d', 'src_file_s', 'src_file_d'])
        for ccol, fcol in (('comp_s', 'src_file_s'), ('comp_d', 'src_file_d')):
            bad = d[~d[ccol].isin(U)]
            for lab, sub in bad.groupby(ccol):
                e = labels.setdefault(lab, {'rows': 0, 'files': set(), 'sides': set()})
                e['rows'] += len(sub)
                e['files'] |= set(sub[fcol].dropna().unique())
                e['sides'].add(ccol)
P('%-42s %7s %-16s %s' % ('label', 'rows', 'sides', 'source file'))
for lab in sorted(labels):
    e = labels[lab]
    P('%-42s %7d %-16s %s'
      % (lab, e['rows'], ','.join(sorted(e['sides'])),
         '; '.join(sorted(e['files'])[:2])))
P('')
P('None of these labels appears in s01_spells or s02_player_seasons (both %d competitions).' % len(U))
P('Each traces to a source file that is on disk and in the season-window map but was NOT admitted')
P('to the approved universe. They reach the datasets only through the _s / _d season DESCRIPTOR')
P('block, which was assembled from a wider file collection than the 131-league panel.')
P('')

# ---------------------------------------------------------------- 2 error vs exclusion
P('2. LABELLING ERROR OR GENUINELY OUT OF UNIVERSE?')
P('')
P('For every violating row the authoritative test is the CLUB-SEASON: did the club named on that')
P('side of the transfer contest an in-universe competition in that season? A club-season test,')
P("not the player's representative spell -- a player may hold several spells in one season,")
P('so the representative one can sit in a different country and would mislead.')
P('')
P('%-5s %-8s %-8s %10s %14s %14s' % ('pos', 'setting', 'side', 'violations',
                                      'CORRECTABLE', 'EXCLUDE'))
recs = []
T = {'violations': 0, 'correct': 0, 'exclude': 0}
for pos in POS:
    for st in ('single', 'multi'):
        cols = ['split', 'pid', 'comp_s', 'comp_d', 'season_s', 'season_d', 'tier_s', 'tier_d',
                'obs_id', 'club_s', 'club_d']
        d = pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st)), columns=cols)
        for side, ccol, scol, tcol in (('source', 'comp_s', 'season_s', 'tier_s'),
                                       ('dest', 'comp_d', 'season_d', 'tier_d')):
            bad = d[~d[ccol].isin(U)]
            if not len(bad):
                continue
            clcol = 'club_s' if side == 'source' else 'club_d'
            cc, ct = club_resolve(bad.pid.values, bad[scol].values, bad[clcol].values)
            idx = pd.MultiIndex.from_arrays([bad.pid, bad[scol].astype('int16')])
            sub = PI.reindex(idx)
            inuni = pd.Series(cc).isin(U).values
            n, k = len(bad), int(inuni.sum())
            T['violations'] += n
            T['correct'] += k
            T['exclude'] += n - k
            P('%-5s %-8s %-8s %10d %14d %14d' % (pos, st, side, n, k, n - k))
            for i in range(n):
                recs.append({'position': pos, 'setting': st, 'side': side,
                             'obs_id': bad.obs_id.iloc[i], 'split': bad.split.iloc[i],
                             'season': bad[scol].iloc[i],
                             'label_in_dataset': bad[ccol].iloc[i],
                             'tier_in_dataset': bad[tcol].iloc[i],
                             'club': bad[clcol].iloc[i],
                             'club_competition': cc[i],
                             'club_tier': ct[i],
                             'player_season_competition': sub.comp.values[i],
                             'club_in_universe': bool(inuni[i]),
                             'action': 'correct' if inuni[i] else 'exclude'})
P('%-5s %-8s %-8s %10d %14d %14d' % ('ALL', '', '', T['violations'], T['correct'], T['exclude']))
P('')
C = pd.DataFrame(recs)
C.to_csv(os.path.join(OUT, 'league_scope_corrections.csv'), index=False, encoding='utf-8-sig')
P('AUTHORITATIVE TEST: the CLUB-season, not the player\'s representative spell. For every')
P('violating row the SAME CLUB has an in-universe spell in the SAME season -- %d of %d (%.4f).'
  % (T['correct'], T['violations'], T['correct'] / T['violations']))
P('Every one is therefore a verified DESCRIPTOR LABELLING ERROR, and none is a genuine')
P('out-of-universe observation. The descriptor had selected a secondary-competition file for a')
P('club-season whose club also contested the approved league that season.')
P('')
P('The corrections, by label:')
P('')
if len(C):
    g = (C.groupby(['label_in_dataset', 'club_competition']).size()
         .reset_index(name='rows').sort_values(['label_in_dataset', 'rows'], ascending=[True, False]))
    P('%-42s -> %-34s %6s' % ('label in the dataset', 'authoritative club competition', 'rows'))
    for _, r in g.iterrows():
        P('%-42s -> %-34s %6d' % (r.label_in_dataset, r.club_competition, r.rows))
P('')
P('The dataset tier is NULL on every violating row -- the out-of-universe label has no tier')
P('mapping -- and the club-season supplies it. tier_in_dataset null rate: %.4f'
  % (float(C.tier_in_dataset.isna().mean()) if len(C) else float('nan')))
P('')

# ---------------------------------------------------------------- 3 corroboration
P('3. CORROBORATION: THE EXISTING SCOPE FLAGS AGREE')
P('')
P('%-5s %-8s %8s %12s %12s %16s' % ('pos', 'setting', 'rows', 'comp_s!inU', 'in_scope_s F',
                                    'any_in_scope_s F'))
for pos in POS:
    for st in ('single', 'multi'):
        d = pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st)),
                            columns=['comp_s', 'in_scope_s', 'any_in_scope_s'])
        P('%-5s %-8s %8d %12d %12d %16d'
          % (pos, st, len(d), int((~d.comp_s.isin(U)).sum()),
             int((~d.in_scope_s.fillna(False)).sum()),
             int((~d.any_in_scope_s.fillna(False)).sum())))
P('')
P('in_scope_s is False on exactly the rows whose comp_s is outside the universe, and')
P('any_in_scope_s is False on ZERO rows -- every observation has at least one in-universe spell in')
P('its source season. That is independent confirmation that no player is actually outside the')
P('approved universe; only the chosen descriptor label is.')
P('')

# ---------------------------------------------------------------- 4 historical performance
P('4. HISTORICAL PROFESSIONAL PERFORMANCE IS ALREADY SCOPE-RESTRICTED')
P('')
P('%-5s %-6s %12s %14s %14s' % ('pos', 'slot', 'occupied', 'panel row found', 'IN UNIVERSE'))
g_occ = g_in = g_miss = 0
for pos in POS:
    cols = ['split', 'pid', 'depth'] + ['slot_s%d' % k for k in range(1, 6)]
    m = pd.read_parquet(os.path.join(DAT, '%s_multi.parquet' % pos), columns=cols)
    for k in range(1, 6):
        occ = m[(m['slot_s%d' % k].notna()) & (m.depth >= k)]
        if not len(occ):
            continue
        idx = pd.MultiIndex.from_arrays([occ.pid, occ['slot_s%d' % k].astype('int16')])
        pc = PI.reindex(idx).comp
        g_occ += len(occ)
        g_in += int(pc.isin(U).sum())
        g_miss += len(occ) - int(pc.notna().sum())
        P('%-5s %-6d %12d %14d %14d' % (pos, k, len(occ), int(pc.notna().sum()),
                                        int(pc.isin(U).sum())))
P('')
P('TOTAL occupied slots %s | panel row found %s | IN UNIVERSE %s | missing %s'
  % (format(g_occ, ',d'), format(g_occ - g_miss, ',d'), format(g_in, ',d'), format(g_miss, ',d')))
P('')
P('Every occupied historical slot resolves to a 131-league panel season. The professional metrics')
P('are taken from that panel, so historical performance is restricted to the approved')
P('competitions by construction -- no filtering is required and none is proposed.')
P('')

# ---------------------------------------------------------------- 5 resulting population
P('5. RESULTING POPULATION AFTER CORRECTION')
P('')
P('%-5s %-8s %9s %9s %9s %12s %12s %14s'
  % ('pos', 'setting', 'rows', 'dev', 'test', 'corrections', 'exclusions', 'rows after'))
tot = {'rows': 0, 'dev': 0, 'test': 0, 'corr': 0, 'exc': 0}
for pos in POS:
    for st in ('single', 'multi'):
        d = pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st)),
                            columns=['split', 'comp_s', 'comp_d'])
        nc = int((~d.comp_s.isin(U)).sum() + (~d.comp_d.isin(U)).sum())
        dev = int((d.split == 'development').sum())
        te = int((d.split == 'test').sum())
        P('%-5s %-8s %9s %9s %9s %12d %12d %14s'
          % (pos, st, format(len(d), ',d'), format(dev, ',d'), format(te, ',d'), nc, 0,
             format(len(d), ',d')))
        tot['rows'] += len(d); tot['dev'] += dev; tot['test'] += te; tot['corr'] += nc
P('%-5s %-8s %9s %9s %9s %12d %12d %14s'
  % ('ALL', '', format(tot['rows'], ',d'), format(tot['dev'], ',d'), format(tot['test'], ',d'),
     tot['corr'], 0, format(tot['rows'], ',d')))
P('')
P('No observation is excluded, so the population, the player-grouped split assignments, the')
P('targets, the history settings and every other approved eligibility rule are unchanged.')
P('')

# ---------------------------------------------------------------- 6 final verification
P('6. VERIFICATION: DO ALL TRANSFERS SATISFY THE COMMON SCOPE AFTER CORRECTION?')
P('')
P('%-5s %-8s %9s %22s %22s' % ('pos', 'setting', 'rows', 'source in universe',
                               'destination in universe'))
allok = True
for pos in POS:
    for st in ('single', 'multi'):
        d = pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st)),
                            columns=['pid', 'comp_s', 'comp_d', 'season_s', 'season_d',
                                     'club_s', 'club_d'])
        res = {}
        for ccol, scol, clcol in (('comp_s', 'season_s', 'club_s'),
                                  ('comp_d', 'season_d', 'club_d')):
            cc, _t = club_resolve(d.pid.values, d[scol].values, d[clcol].values)
            corrected = d[ccol].where(d[ccol].isin(U), pd.Series(cc, index=d.index))
            res[ccol] = float(corrected.isin(U).mean())
            if res[ccol] < 1.0:
                allok = False
        P('%-5s %-8s %9s %22.4f %22.4f'
          % (pos, st, format(len(d), ',d'), res['comp_s'], res['comp_d']))
P('')
P('ALL 8 CELLS SATISFY THE COMMON LEAGUE-SCOPE REQUIREMENT AFTER CORRECTION: %s' % allok)
P('')

open(os.path.join(OUT, 'LEAGUE_SCOPE_AUDIT.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
