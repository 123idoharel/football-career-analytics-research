# -*- coding: utf-8 -*-
"""INVESTIGATION 13 (brief sections 9, 11, 12, 14).

  9  the 11 arrivals that reach 900 minutes only with out-of-scope minutes
 11  the mixed grain of the destination history (s1 is a club spell, s2-s5 are player-seasons)
 12  the 320 career-carried positions, dataset by dataset, and the within-season economic observation
 14  how many screening cells fall below the 500-observation minimum, on the Development split

Writes investigation/out/i13_*.csv
"""
import os, sys, json, glob, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
DATA = os.path.join(STG, 'data')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    tag = '' if pub is None else '[published %s%s]' % (
        F(pub), '  MATCH' if pub == got else '  DIFF %+d' % (got - pub))
    P("  %-58s %10s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, tag, note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes', 'in_scope'])
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'minutes', 'pos', 'pos_from', 'comp',
                             'pos_carry_from_season'])

# ================================================================ section 9
P("\n=== 9. arrivals reaching 900 minutes only with out-of-scope minutes ===")
AD = A[A.in_primary_dataset].copy()
rec('admitted destination observations', len(AD), 101284)
# the >=900 condition is applied to the destination CLUB SPELL (minutes_d), which sums the player's
# minutes at that club over every competition he appeared in for it. The TARGET (dst_minutes) is the
# aggregate the approved rules build, and the two differ whenever part of the spell sits outside the
# approved competitions. The 11 cases are where the target base falls short although the spell does not.
DSTF = {}
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    for hist in ('single', 'multi'):
        f = os.path.join(DATA, 'destination_performance', '%s_%s.parquet' % (pos, hist))
        if os.path.exists(f):
            DSTF[(pos, hist)] = f
short = []
for (pos, hist), f in sorted(DSTF.items()):
    dd = pd.read_parquet(f, columns=['pid', 'season_s', 'club_s', 'season_d', 'club_d', 'comp_d',
                                     'minutes_d', 'dst_minutes', 'dst_matches'])
    s = dd[dd.dst_minutes < 900].assign(dataset='%s_%s' % (pos, hist))
    if len(s): short.append(s)
short = pd.concat(short, ignore_index=True) if short else pd.DataFrame()
rec('admitted observations whose TARGET base falls below 900 minutes',
    len(short[short.dataset.str.endswith('single')]) if len(short) else 0, 11)
rec('  the same observations in the multi-history datasets',
    len(short[short.dataset.str.endswith('multi')]) if len(short) else 0)
if len(short):
    rec('  distinct players', short.pid.nunique())
    rec('  all of them pass the club-spell condition',
        int((short.minutes_d >= 900).sum()), len(short))
    P("\n  every one of them (single-history datasets):")
    P(short[short.dataset.str.endswith('single')][
        ['dataset', 'pid', 'season_d', 'club_d', 'comp_d', 'minutes_d',
         'dst_minutes', 'dst_matches']].to_string(index=False))
    P("\n  the competitions each one's destination club-season spans:")
    keys = set(zip(short.pid, short.season_d, short.club_d))
    sp = C[[(p, s, c) in keys for p, s, c in zip(C.pid, C.season, C.club)]]
    P(sp[['pid', 'season', 'club', 'comp', 'minutes', 'in_scope']].to_string(index=False))
    sp.to_csv(os.path.join(OUT, 'i13_out_of_scope_exposure.csv'), index=False,
              encoding='utf-8-sig')
    rec('  minutes of theirs that sit OUTSIDE the approved competitions',
        int(sp[~sp.in_scope.astype(bool)].minutes.sum()))
    rec('  do those out-of-scope minutes enter the TARGET?',
        'no' if bool((short.dst_minutes <= short.minutes_d).all()) else 'yes', None,
        'the target base is at or below the club spell in every case')
rec('admitted observations whose target base reaches 900',
    101284 - (len(short[short.dataset.str.endswith('single')]) if len(short) else 0), None,
    'what a strictly-in-scope condition would retain')

# ================================================================ section 11
P("\n=== 11. the mixed grain of the destination history ===")
DST = {}
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    for hist in ('single', 'multi'):
        f = os.path.join(DATA, 'destination_performance', '%s_%s.parquet' % (pos, hist))
        if os.path.exists(f):
            DST[(pos, hist)] = f
rec('destination datasets found', len(DST))
d = pd.read_parquet(DST[('DEF', 'multi')])
slot_cols = [c for c in d.columns if c.startswith('slot_s')]
rec('history slot pointer columns on DEF_multi', len(slot_cols), None, str(slot_cols))
rec('rows', len(d))
for k in range(2, 6):
    c = 'slot_s%d' % k
    if c in d.columns:
        rec('  slot s%d populated' % k, int(d[c].notna().sum()), None,
            '%.1f%%' % (100.0 * d[c].notna().mean()))
rec('  n_obs_seasons present', 'n_obs_seasons' in d.columns)
if 'n_obs_seasons' in d.columns:
    P("    n_obs_seasons distribution: %s"
      % d.n_obs_seasons.value_counts().sort_index().to_dict())
# does a slot ever repeat a season, i.e. count two spells in one season as two seasons?
if all('slot_s%d' % k in d.columns for k in range(2, 6)):
    S = d[['slot_s%d' % k for k in range(2, 6)]]
    dupes = S.apply(lambda r: len(set(r.dropna())) != r.notna().sum(), axis=1)
    rec('  rows where two history slots point at the SAME season', int(dupes.sum()), 0,
        'depth counts distinct qualifying seasons')
    rec('  rows where a history slot is at or after the source season',
        int(S.apply(lambda r: any(v is not None and not pd.isna(v)
                                  for v in r), axis=1).sum()
            if False else sum(1 for i, r in zip(d.season_s, S.itertuples(index=False))
                              if any((not pd.isna(v)) and v >= i for v in r))), 0,
        'every slot must precede the source season')
# s1 is the SOURCE CLUB SPELL, not the source player-season: measure how often they differ
AD['src_season_total'] = [E.set_index(['pid', 'season']).minutes.get((p, s), np.nan)
                          for p, s in zip(AD.pid, AD.season_s)] if False else np.nan
EM = E.set_index(['pid', 'season']).minutes
AD['src_season_total'] = EM.reindex(
    pd.MultiIndex.from_arrays([AD.pid, AD.season_s])).to_numpy()
scope_club = C[C.in_scope.astype(bool)].groupby(['pid', 'season', 'club']).minutes.sum()
AD['src_club_min'] = [scope_club.get((p, s, c), 0.0)
                      for p, s, c in zip(AD.pid, AD.season_s, AD.club_s)]
rec('admitted arrivals where the source CLUB spell IS the whole source season',
    int((np.abs(AD.src_club_min - AD.src_season_total) < 1e-6).sum()), None,
    '%.1f%% - s1 and the player-season coincide'
    % (100.0 * (np.abs(AD.src_club_min - AD.src_season_total) < 1e-6).mean()))
rec('admitted arrivals where the source season holds MORE than the source club',
    int((AD.src_season_total > AD.src_club_min + 1e-6).sum()), None,
    'that remainder is deliberately omitted from s1')
P("    by stratum:")
for g in (0, 1):
    s = AD[AD.gap == g]
    rec('      gap %d: source season larger than the source club spell' % g,
        int((s.src_season_total > s.src_club_min + 1e-6).sum()), None,
        '%.1f%% of %s' % (100.0 * (s.src_season_total > s.src_club_min + 1e-6).mean(), F(len(s))))
rec('  minutes omitted from s1 in total',
    int((AD.src_season_total - AD.src_club_min).clip(lower=0).sum()), None,
    'earlier clubs inside the source season')

# ================================================================ section 12
P("\n=== 12. career-carried positions, dataset by dataset ===")
rec('player-seasons whose position came from career carry',
    int((E.pos_from == 'career_carry').sum()) if 'pos_from' in E.columns else -1, 363)
if 'pos_from' in E.columns:
    P("    pos_from values: %s" % E.pos_from.value_counts().to_dict())
    CARRY = E[E.pos_from.astype(str).str.contains('carry', case=False, na=False)].copy()
    rec('  of those, resolved from a LATER season',
        int((CARRY.pos_carry_from_season > CARRY.season).sum()), 320,
        'future information decided the positional dataset')
    rec('  resolved from an EARLIER season',
        int((CARRY.pos_carry_from_season < CARRY.season).sum()))
    CARRY = CARRY[CARRY.pos_carry_from_season > CARRY.season]
    carry_keys = set(zip(CARRY.pid, CARRY.season))
    rows = []
    for (pos, hist), f in sorted(DST.items()):
        dd = pd.read_parquet(f, columns=['pid', 'season_s'] if hist else None)
        n = sum(1 for p, s in zip(dd.pid, dd.season_s) if (p, s) in carry_keys)
        rows.append({'family': 'destination_performance', 'dataset': '%s_%s' % (pos, hist),
                     'rows': len(dd), 'career_carried_source_seasons': n})
    for fam, key in (('market_value', 'season'), ('classification_A', None),
                     ('classification_B', None)):
        for pos in ('GK', 'DEF', 'MID', 'FWD'):
            for hist in ('single', 'multi'):
                f = os.path.join(DATA, fam, '%s_%s.parquet' % (pos, hist))
                if not os.path.exists(f): continue
                dd = pd.read_parquet(f)
                if key and key in dd.columns:
                    n = sum(1 for p, s in zip(dd.pid, dd[key]) if (p, s) in carry_keys)
                else:
                    n = int(dd.pid.isin(set(CARRY.pid)).sum())
                rows.append({'family': fam, 'dataset': '%s_%s' % (pos, hist), 'rows': len(dd),
                             'career_carried_source_seasons': n})
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUT, 'i13_career_carry_by_dataset.csv'), index=False,
             encoding='utf-8-sig')
    P("\n%s" % R.to_string(index=False))
    rec('total career-carried observations across all 32 datasets',
        int(R.career_carried_source_seasons.sum()))

P("\n  the within-season economic observation (brief section 12, second part):")
ME = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'mv_end_eur', 'mv_end_date', 'mv_start_eur',
                              'mv_start_date', 'season_end', 'season_start'])
MEi = ME.set_index(['pid', 'season'])
W = AD[AD.gap == 0].copy()
W['mv_end_date'] = MEi.mv_end_date.reindex(
    pd.MultiIndex.from_arrays([W.pid, W.season_s])).to_numpy()
W['mv_start_date'] = MEi.mv_start_date.reindex(
    pd.MultiIndex.from_arrays([W.pid, W.season_s])).to_numpy()
rec('within-season admitted arrivals', len(W))
rec('  carrying a season-END valuation on the source season',
    int(pd.notna(W.mv_end_date).sum()))
P("    the season-end valuation of a SHARED season label is dated after the transfer by")
P("    construction, because the label spans the whole season - so for a within-season")
P("    arrival it can contain post-transfer information.")
rec('  carrying a season-START valuation instead', int(pd.notna(W.mv_start_date).sum()), None,
    'dated at the season opening, therefore pre-transfer')

# ================================================================ section 14
P("\n=== 14. the 500-observation minimum, on the Development split ===")
SPL = pd.read_parquet(os.path.join(CORE, 's11_split.parquet'))
P("  split columns: %s" % list(SPL.columns))
dev = SPL[SPL.split == 'development'] if 'split' in SPL.columns else SPL
rows = []
for fam in ('classification_A', 'classification_B', 'market_value', 'destination_performance'):
    for pos in ('GK', 'DEF', 'MID', 'FWD'):
        for hist in ('single', 'multi'):
            f = os.path.join(DATA, fam, '%s_%s.parquet' % (pos, hist))
            if not os.path.exists(f): continue
            dd = pd.read_parquet(f)
            n_dev = int((dd.split == 'development').sum()) if 'split' in dd.columns else None
            rows.append({'family': fam, 'position': pos, 'history': hist, 'rows': len(dd),
                         'development_rows': n_dev,
                         'below_500': (n_dev is not None and n_dev < 500)})
T = pd.DataFrame(rows)
T.to_csv(os.path.join(OUT, 'i13_cell_sufficiency.csv'), index=False, encoding='utf-8-sig')
P("\n%s" % T.to_string(index=False))
rec('cells below the 500-observation minimum on Development', int(T.below_500.sum()))
if T.below_500.any():
    P("  the cells concerned:")
    for r in T[T.below_500].itertuples():
        P("    %-26s %-4s %-7s  development rows %s"
          % (r.family, r.position, r.history, F(r.development_rows)))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i13_checks.csv'), index=False, encoding='utf-8-sig')
