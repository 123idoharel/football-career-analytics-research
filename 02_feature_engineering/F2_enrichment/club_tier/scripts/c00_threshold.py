# -*- coding: utf-8 -*-
"""
C00 -- ESTABLISHING THE VALUATION-COVERAGE THRESHOLD.

WHAT IS INVESTIGATED AND WHY
  The approved design prefers squad market value "where valuation coverage is sufficiently high and
  representative", and falls back to reliable goal difference per match otherwise. That requires a
  defensible numeric threshold rather than a round number chosen by taste. Because the measure is
  chosen PER COMPETITION-SEASON (mixing euros and goal differences inside one ranking is not
  allowed), the threshold is established at the competition-season level.

  Two independent reliability criteria are measured against coverage:

    A. PERSISTENCE -- club strength is persistent, so a reliable measure must reproduce its own
       ordering in the adjacent season. Rank autocorrelation of the value measure between S and
       S+1, within competition. This needs no external ground truth.

    B. EXTERNAL AGREEMENT -- within-competition-season rank agreement between the value ordering
       and the (gated) goal-difference ordering. Not ground truth, but an independently sourced
       strength measure.

  A reliable measure should score well on both. The threshold is placed where either collapses.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
CORE = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                    'feature_engineering', 'stage_01_data_construction', 'data', '_core')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'club_tier', 'evidence')
os.makedirs(OUT, exist_ok=True)
L = []


def P(s=''):
    print(s)
    L.append(s)


def head(s):
    P()
    P('=' * 104)
    P(s)
    P('=' * 104)


def sp(a, b, nmin=8):
    a, b = pd.Series(a).astype(float), pd.Series(b).astype(float)
    m = a.notna() & b.notna()
    return float(a[m].rank().corr(b[m].rank())) if m.sum() >= nmin else np.nan


head('C00 -- VALUATION-COVERAGE THRESHOLD')

S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'comp', 'tier', 'minutes', 'matches',
                              'pos_primary', 'mv_start_eur', 'Goals', 'Conceded goals',
                              'Shots against'])
S1['is_gk'] = S1.pos_primary.astype(str).str.upper().str.startswith('GK')

# ---- the defensive validity gate, carried over from the approved investigation (x02 section 2.1)
gk = S1[S1.is_gk & (S1.matches >= 5)].copy()
gk['sa_per_match'] = gk['Shots against'] / gk.matches.replace(0, np.nan)
GATE = (S1.groupby(['comp', 'season'])
        .agg(scored=('Goals', 'sum'), conceded=('Conceded goals', 'sum')).reset_index()
        .merge(gk.groupby(['comp', 'season']).sa_per_match.median().rename('sa_med'),
               on=['comp', 'season'], how='left'))
GATE['ratio'] = GATE.conceded / GATE.scored.replace(0, np.nan)
GATE['def_valid'] = ((GATE.ratio - 1).abs() <= 0.10) & (GATE.sa_med >= 2.0)

# ---- club-season-competition cells
CS = (S1.groupby(['comp', 'season', 'club'])
      .agg(tier=('tier', 'first'), minutes=('minutes', 'sum'), max_matches=('matches', 'max'),
           goals=('Goals', 'sum'), conceded=('Conceded goals', 'sum')).reset_index())
mv = (S1.assign(w=S1.minutes * S1.mv_start_eur.fillna(0),
                wn=S1.minutes * S1.mv_start_eur.notna())
      .groupby(['comp', 'season', 'club'])
      .agg(wsum=('w', 'sum'), wn=('wn', 'sum'), mins=('minutes', 'sum')).reset_index())
mv['sv_mean'] = mv.wsum / mv.wn.replace(0, np.nan)
mv['sv_cover'] = mv.wn / mv.mins.replace(0, np.nan)
CS = CS.merge(mv[['comp', 'season', 'club', 'sv_mean', 'sv_cover']],
              on=['comp', 'season', 'club'], how='left')
CS = CS.merge(GATE[['comp', 'season', 'def_valid']], on=['comp', 'season'], how='left')
CS['gpm'] = CS.goals / CS.max_matches.replace(0, np.nan)
CS['gdpm'] = np.where(CS.def_valid.fillna(False),
                      (CS.goals - CS.conceded) / CS.max_matches.replace(0, np.nan), np.nan)
assert len(CS) == len(CS.drop_duplicates(['comp', 'season', 'club'])), 'cell key not unique'
P('   club-season-competition cells : %s' % format(len(CS), ',d'))
P('   competition-seasons           : %s'
  % format(len(CS.drop_duplicates(['comp', 'season'])), ',d'))

# ---- competition-season valuation coverage: minutes-weighted, pooled over the whole league
LC = (mv.groupby(['comp', 'season']).agg(wn=('wn', 'sum'), mins=('mins', 'sum')).reset_index())
LC['league_val_cover'] = LC.wn / LC.mins.replace(0, np.nan)
LC = LC.merge(CS.groupby(['comp', 'season'])
              .agg(n_clubs=('club', 'nunique'), tier=('tier', 'first'),
                   def_valid=('def_valid', 'first')).reset_index(), on=['comp', 'season'])
P()
P('   league valuation coverage: min %.4f | q05 %.4f | q25 %.4f | median %.4f | q95 %.4f'
  % (LC.league_val_cover.min(), LC.league_val_cover.quantile(.05),
     LC.league_val_cover.quantile(.25), LC.league_val_cover.median(),
     LC.league_val_cover.quantile(.95)))

# ---- criterion A: persistence of the value ordering into the next season
head('A. PERSISTENCE -- does the value ordering reproduce itself in the adjacent season?')
P('   For each competition and each consecutive season pair, the Spearman correlation between the')
P('   clubs\' value ranks in S and in S+1, over clubs present in both. A measure that cannot')
P('   reproduce its own ordering one season later is measuring noise.')
P()
nxt = CS[['comp', 'season', 'club', 'sv_mean', 'gdpm']].copy()
nxt['season'] = nxt.season - 1
PAIR = CS.merge(nxt.rename(columns={'sv_mean': 'sv_next', 'gdpm': 'gd_next'}),
                on=['comp', 'season', 'club'], how='inner')
assert len(PAIR) == len(PAIR.drop_duplicates(['comp', 'season', 'club']))

rows = []
for (c, s), g in PAIR.groupby(['comp', 'season']):
    rows.append({'comp': c, 'season': s, 'n': len(g),
                 'persist_value': sp(g.sv_mean, g.sv_next),
                 'persist_gd': sp(g.gdpm, g.gd_next)})
PER = pd.DataFrame(rows).merge(LC[['comp', 'season', 'league_val_cover', 'n_clubs', 'tier']],
                               on=['comp', 'season'], how='left')

BINS = [(0.00, 0.30), (0.30, 0.50), (0.50, 0.65), (0.65, 0.75), (0.75, 0.85),
        (0.85, 0.95), (0.95, 1.01)]
P('   %-18s %8s %16s %16s' % ('league coverage', 'cells', 'value persistence', 'GD persistence'))
P('-' * 104)
ev = []
for lo, hi in BINS:
    g = PER[(PER.league_val_cover >= lo) & (PER.league_val_cover < hi)]
    if not len(g):
        continue
    P('   [%.2f, %.2f)%-7s %8d %16.4f %16.4f'
      % (lo, hi, '', len(g), g.persist_value.mean(), g.persist_gd.mean()))
    ev.append({'bin_lo': lo, 'bin_hi': hi, 'cells': len(g),
               'persist_value': float(g.persist_value.mean()),
               'persist_gd': float(g.persist_gd.mean())})

# ---- criterion B: agreement with the independent sporting measure
head('B. EXTERNAL AGREEMENT -- value ordering against the gated goal-difference ordering')
P('   Within competition-season, over the 86.32%% of competition-seasons whose defensive fields')
P('   pass the validity gate. Goal difference is not ground truth, but it is sourced entirely')
P('   independently of market value.')
P()
rows = []
for (c, s), g in CS.groupby(['comp', 'season']):
    rows.append({'comp': c, 'season': s, 'agree': sp(g.sv_mean, g.gdpm)})
AGR = pd.DataFrame(rows).merge(LC[['comp', 'season', 'league_val_cover', 'n_clubs']],
                               on=['comp', 'season'], how='left')
P('   %-18s %8s %18s' % ('league coverage', 'cells', 'value vs GD'))
P('-' * 104)
for i, (lo, hi) in enumerate(BINS):
    g = AGR[(AGR.league_val_cover >= lo) & (AGR.league_val_cover < hi)]
    if not len(g):
        continue
    P('   [%.2f, %.2f)%-7s %8d %18.4f' % (lo, hi, '', len(g), g.agree.mean()))
    for e in ev:
        if e['bin_lo'] == lo:
            e['agree_value_gd'] = float(g.agree.mean())
pd.DataFrame(ev).to_csv(os.path.join(OUT, 'c00_threshold.csv'), index=False,
                        encoding='utf-8-sig')

# ---- the decision
head('DECISION')
hi_p = PER[PER.league_val_cover >= 0.60].persist_value.mean()
lo_p = PER[PER.league_val_cover < 0.60].persist_value.mean()
hi_a = AGR[AGR.league_val_cover >= 0.60].agree.mean()
lo_a = AGR[AGR.league_val_cover < 0.60].agree.mean()
P('   At a 0.60 league-coverage threshold:')
P('      persistence   >= 0.60 : %.4f   vs  < 0.60 : %.4f   (gap %+.4f)'
  % (hi_p, lo_p, hi_p - lo_p))
P('      agreement     >= 0.60 : %.4f   vs  < 0.60 : %.4f   (gap %+.4f)'
  % (hi_a, lo_a, hi_a - lo_a))
P()
for t in [0.40, 0.50, 0.60, 0.70, 0.80]:
    above = LC[LC.league_val_cover >= t]
    P('   threshold %.2f -> %5d of %d competition-seasons use value (%.4f); '
      'of the remainder %.4f are gate-valid and can use goal difference'
      % (t, len(above), len(LC), len(above) / len(LC),
         LC[LC.league_val_cover < t].def_valid.fillna(False).mean()))
P()
P('   Competition-seasons that would have NEITHER measure, by threshold:')
for t in [0.40, 0.50, 0.60, 0.70, 0.80]:
    nb = LC[(LC.league_val_cover < t) & (~LC.def_valid.fillna(False))]
    P('      threshold %.2f -> %3d competition-seasons (%.4f), %s club-seasons'
      % (t, len(nb), len(nb) / len(LC),
         format(int(CS.merge(nb[['comp', 'season']], on=['comp', 'season']).shape[0]), ',d')))
LC.to_csv(os.path.join(OUT, 'c00_league_coverage.csv'), index=False, encoding='utf-8-sig')

head('C. LOCATING THE CROSSOVER, AND A PER-CLUB COVERAGE FLOOR')
P('   The threshold that matters is where the value measure stops being MORE reliable than the')
P('   fallback it would be replaced by. Finer bins around the crossover:')
P()
P('   %-18s %8s %16s %16s %10s' % ('league coverage', 'cells', 'value persist', 'GD persist',
                                   'value wins'))
P('-' * 104)
FINE = [(0.00, 0.15), (0.15, 0.25), (0.25, 0.35), (0.35, 0.45), (0.45, 0.55), (0.55, 0.70)]
cross = []
for lo, hi in FINE:
    g = PER[(PER.league_val_cover >= lo) & (PER.league_val_cover < hi)]
    if len(g) < 5:
        continue
    pv, pg = g.persist_value.mean(), g.persist_gd.mean()
    P('   [%.2f, %.2f)%-7s %8d %16.4f %16.4f %10s'
      % (lo, hi, '', len(g), pv, pg, 'YES' if pv > pg else 'no'))
    cross.append({'bin_lo': lo, 'bin_hi': hi, 'cells': len(g), 'persist_value': float(pv),
                  'persist_gd': float(pg), 'value_wins': bool(pv > pg)})
pd.DataFrame(cross).to_csv(os.path.join(OUT, 'c00_crossover.csv'), index=False,
                           encoding='utf-8-sig')
P()
P('   A PER-CLUB floor is needed as well: a club whose own valuation coverage is low has an')
P('   unrepresentative squad-value mean even inside a well-covered league. Persistence of a')
P('   the value rank of a club, binned by that same club OWN sv_cover, in well-covered leagues:')
P()
WELL = PAIR.merge(LC[['comp', 'season', 'league_val_cover']], on=['comp', 'season'])
WELL = WELL[WELL.league_val_cover >= 0.70]
WELL['dev'] = (WELL.sv_mean.rank(pct=True) - WELL.sv_next.rank(pct=True)).abs()
P('   %-20s %10s %22s' % ('club sv_cover', 'club-seasons', 'mean |rank shift| S->S+1'))
P('-' * 104)
for lo, hi in [(0.00, 0.30), (0.30, 0.50), (0.50, 0.70), (0.70, 0.90), (0.90, 1.01)]:
    g = WELL[(WELL.sv_cover >= lo) & (WELL.sv_cover < hi)]
    if len(g) < 20:
        continue
    P('   [%.2f, %.2f)%-9s %10d %22.4f' % (lo, hi, '', len(g), g.dev.mean()))
P()
P('   A lower |rank shift| means a more stable, more trustworthy club-level estimate.')

P()
P('=' * 104)
P('END OF C00 -- threshold evidence only; no tier assigned.')
P('=' * 104)
with open(os.path.join(OUT, 'c00_threshold.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
