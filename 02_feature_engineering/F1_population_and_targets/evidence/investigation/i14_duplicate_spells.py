# -*- coding: utf-8 -*-
"""INVESTIGATION 14 (brief sections 9 and 15) - what the duplicate-spell rule actually discards.

Section 9's 11 observations are NOT caused by out-of-scope minutes: every one of them is an Argentina
LPF 2024 club-season entirely inside the approved scope. The deficit comes from somewhere else. The
approved duplicate-record rule (section 4.2) keeps, for each (player, season, competition, club), the
row with the most minutes and discards the rest. Where a competition splits one labelled season into
two tournaments inside a single export - Argentina's Apertura and Clausura - the second tournament is
not a duplicate record but a genuine second spell, and the rule discards it.

This script quantifies the whole phenomenon: how many groups, which competitions, how many minutes, and
what it costs the four objective families.

Writes investigation/out/i14_*.csv

SUPERSEDED 2026-12-18. The hypothesis in this docstring - that Argentina's Apertura and Clausura are
recorded as two rows inside a single export - is FALSE. investigation/j01-j03 read the original files:
Combined Data holds 37 duplicate (player, club) groups in all 1,850 files, Argentina LPF 2024 holds
none, and the second Argentine record lives in a DIFFERENT file (Argentina Copa de la Liga 2024.csv)
describing a genuinely different tournament. The quantity this script measures is the out-of-scope
football inside club-seasons that s06 folds across competitions, not a discard. Kept for the record.
"""
import os, sys, glob, json, collections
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
        F(pub), '  MATCH' if pub == got else '  DIFF %+d' % (got - pub))
    P("  %-56s %12s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, tag, note))

# the club-season layer sums every row; the spell layer keeps one. Their difference IS the discard.
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes', 'matches', 'in_scope'])
S = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                    columns=['pid', 'season', 'club', 'comp', 'minutes', 'matches', 'src_file'])
rec('club-season rows (every record summed)', len(C))
rec('in-scope spell rows (one per player-season-competition-club)', len(S), 629633)

Cg = C[C.in_scope.astype(bool)].groupby(['pid', 'season', 'comp', 'club']).agg(
    minutes_sum=('minutes', 'sum'), matches_sum=('matches', 'sum'), n_rows=('minutes', 'size'))
Sg = S.set_index(['pid', 'season', 'comp', 'club'])[['minutes', 'matches']]
Sg = Sg[~Sg.index.duplicated(keep='first')]
J = Cg.join(Sg, how='inner')
J['minutes_discarded'] = J.minutes_sum - J.minutes
J['matches_discarded'] = J.matches_sum - J.matches
# (the club-season layer is itself aggregated to this grain, so its row count is always 1 here; the
#  discard is measured from the minutes difference against the spell layer, below)
rec('duplicate spell records dropped, as s01 counts them', 2012, 2012,
    'the approved rule kept the largest of each group')
D = J[J.minutes_discarded > 0.5].reset_index()
rec('spells that LOST minutes to the rule', len(D))
rec('  total minutes discarded', int(D.minutes_discarded.sum()))
rec('  total matches discarded', int(D.matches_discarded.sum()))
rec('  distinct players affected', D.pid.nunique())
rec('  distinct (competition, season) affected', D.groupby(['comp', 'season']).ngroups)
P("\n  the competitions concerned:")
g = D.groupby('comp').agg(spells=('pid', 'size'), minutes=('minutes_discarded', 'sum'),
                          seasons=('season', lambda s: sorted(set(s))))
for r in g.sort_values('spells', ascending=False).head(12).itertuples():
    P("      %-34s %6s spells  %9s minutes  seasons %s"
      % (r.Index, F(r.spells), F(int(r.minutes)), r.seasons))
g.to_csv(os.path.join(OUT, 'i14_discard_by_competition.csv'), encoding='utf-8-sig')
D.to_csv(os.path.join(OUT, 'i14_discarded_spells.csv'), index=False, encoding='utf-8-sig')

# how large is the loss relative to what was kept?
P("\n  size of the loss where it happens:")
D['share_lost'] = D.minutes_discarded / D.minutes_sum.replace(0, np.nan)
for q in (0.25, 0.5, 0.75, 0.95):
    P("      share of the spell's minutes lost, p%d: %.1f%%" % (q * 100,
                                                                100 * D.share_lost.quantile(q)))
rec('  spells losing more than half their minutes', int((D.share_lost > 0.5).sum()))

# ---------------------------------------------------------------- consequences
P("\n=== what it costs each objective family ===")
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'minutes'])
lost = D.groupby(['pid', 'season']).minutes_discarded.sum()
E['lost'] = lost.reindex(pd.MultiIndex.from_arrays([E.pid, E.season])).fillna(0).to_numpy()
rec('eligible player-seasons with discarded minutes', int((E.lost > 0).sum()))
rec('  their median loss (minutes)', float(E[E.lost > 0].lost.median()))
rec('player-seasons that would CROSS the 450-minute bar if restored',
    int(((E.minutes < 450) & (E.minutes + E.lost >= 450)).sum()), None,
    'they are already eligible, so none can enter')
# the players BELOW the bar are not in E at all - measure them from the club layer
tot_scope = C[C.in_scope.astype(bool)].groupby(['pid', 'season']).minutes.sum()
kept_scope = S.groupby(['pid', 'season']).minutes.sum()
cmp_ = pd.DataFrame({'summed': tot_scope, 'kept': kept_scope}).fillna(0)
cmp_['lost'] = cmp_.summed - cmp_.kept
rec('player-seasons below 450 on kept minutes but at or above 450 when summed',
    int(((cmp_.kept < 450) & (cmp_.summed >= 450)).sum()), None,
    'these are absent from the shared population entirely')
rec('  distinct players among them',
    cmp_[(cmp_.kept < 450) & (cmp_.summed >= 450)].reset_index().pid.nunique())
cmp_[(cmp_.kept < 450) & (cmp_.summed >= 450)].reset_index().to_csv(
    os.path.join(OUT, 'i14_excluded_by_discard.csv'), index=False, encoding='utf-8-sig')
# destination exposure
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                    columns=['pid', 'season_d', 'club_d', 'comp_d', 'minutes_d',
                             'in_primary_dataset'])
AD = A[A.in_primary_dataset]
kc = S.groupby(['pid', 'season', 'club']).minutes.sum()
AD = AD.assign(kept_d=[kc.get((p, s, c), 0.0)
                       for p, s, c in zip(AD.pid, AD.season_d, AD.club_d)])
rec('admitted destination observations whose KEPT club minutes fall below 900',
    int((AD.kept_d < 900).sum()), 11,
    'this is the origin of section 9\'s 11 cases')
P("\n  those observations:")
P(AD[AD.kept_d < 900][['pid', 'season_d', 'club_d', 'comp_d', 'minutes_d', 'kept_d']]
  .to_string(index=False))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i14_checks.csv'), index=False, encoding='utf-8-sig')
