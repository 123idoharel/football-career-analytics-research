# -*- coding: utf-8 -*-
"""STAGE 1 / s04 - the market value observation table.

One row per (player, anchor season) in the eligible population that carries a resolved season-end
valuation. Targets at season labels Y+1, Y+2 and Y+3 are attached INDEPENDENTLY, each with its own
eligibility flag, per section 4.4:
  - the target is the resolved season-end valuation at the LABEL Y+H, never a substitute;
  - no earlier valuation is promoted to a later horizon;
  - there is no intermediate-season requirement;
  - a target season that ends at or before the anchor season is rejected.
Targets are not restricted to the common league scope (s03); anchors are, by construction.

Targets: y_H = log(MV[Y+H]) - log(MV[Y]).  Absolute values are retained alongside the logarithms.

Output: data/_core/s04_mv_observations.parquet
READ-ONLY on every source.
"""
import os, sys, json, hashlib, datetime
import pandas as pd, numpy as np

STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's04_mv_observations.py', 'run_utc': datetime.datetime.utcnow().isoformat(), 'checks': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-38s %12s %s" % (n, F(g), '' if e is None else '[published %s]  diff %+d'
                           % (F(e), g - e)))

E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'pos', 'tier', 'comp', 'club', 'minutes',
                             'matches', 'age', 'season_end'])
D = pd.read_parquet(os.path.join(CORE, 's02_depth.parquet'),
                    columns=['pid', 'season', 'depth', 'qual_rank', 'n_obs_seasons',
                             'span_years', 'n_gap_years'])
V = pd.read_parquet(os.path.join(CORE, 's03_valuations.parquet'))
chk('eligible_player_seasons', len(E), 427558)
chk('resolved_valuation_cells', len(V))

A = E.merge(D, on=['pid', 'season'], how='left')
A = A.merge(V[['pid', 'season', 'mv_end_eur', 'mv_end_date', 'mv_start_eur',
               'val_comp', 'val_comp_in_scope', 'season_end']]
            .rename(columns={'mv_end_eur': 'mv_anchor_eur', 'mv_end_date': 'mv_anchor_date',
                             'mv_start_eur': 'mv_start_eur_anchor',
                             'val_comp': 'mv_anchor_comp',
                             'val_comp_in_scope': 'mv_anchor_comp_in_scope',
                             'season_end': 'mv_anchor_season_end'}),
            on=['pid', 'season'], how='left')
chk('eligible_rows_with_a_resolved_anchor_valuation', int(A.mv_anchor_eur.notna().sum()))
A = A[A.mv_anchor_eur.notna() & (A.mv_anchor_eur > 0)].copy()
chk('ANCHORS', len(A), 329443)
chk('ANCHOR_players', A.pid.nunique(), 84531)
chk('anchor_valuation_taken_from_outside_the_scope',
    int((~A.mv_anchor_comp_in_scope.fillna(True)).sum()))

# ---------------------------------------------------------------- targets
T = V[['pid', 'season', 'mv_end_eur', 'season_end', 'val_comp_in_scope']].copy()
for H in (1, 2, 3):
    t = T.rename(columns={'season': 'season_t', 'mv_end_eur': 'mv_t%d_eur' % H,
                          'season_end': 'season_end_t%d' % H,
                          'val_comp_in_scope': 't%d_comp_in_scope' % H}).copy()
    t['season'] = t['season_t'] - H
    A = A.merge(t.drop(columns=['season_t']), on=['pid', 'season'], how='left')
    raw = int(A['mv_t%d_eur' % H].notna().sum())
    # section 4.4: a target season that ends at or before the anchor season is rejected
    bad = (A['mv_t%d_eur' % H].notna() &
           (A['season_end_t%d' % H].astype(str) <= A['mv_anchor_season_end'].astype(str)))
    chk('h%d_target_found_before_correspondence_check' % H, raw)
    chk('h%d_rejected_target_ends_at_or_before_anchor' % H, int(bad.sum()),
        {1: 14, 2: 0, 3: 0}[H])
    A.loc[bad, 'mv_t%d_eur' % H] = np.nan
    A['y_%d' % H] = np.where(A['mv_t%d_eur' % H].fillna(0) > 0,
                             np.log(A['mv_t%d_eur' % H]) - np.log(A['mv_anchor_eur']), np.nan)
    A['has_t%d' % H] = A['y_%d' % H].notna()
    chk('HORIZON_+%dy_observations' % H, int(A['has_t%d' % H].sum()),
        {1: 240019, 2: 190232, 3: 148987}[H])
    chk('horizon_+%dy_players' % H, A.loc[A['has_t%d' % H], 'pid'].nunique(),
        {1: 66651, 2: 56202, 3: 47881}[H])

A['n_targets'] = A[['has_t1', 'has_t2', 'has_t3']].sum(axis=1).astype('int8')
chk('anchors_with_no_eligible_target', int((A.n_targets == 0).sum()))
OBS = A[A.n_targets > 0].copy()
chk('MV_OBSERVATIONS_at_least_one_target', len(OBS))
chk('MV_OBSERVATION_players', OBS.pid.nunique())
chk('has_+3y_but_no_+1y', int((OBS.has_t3 & ~OBS.has_t1).sum()), 14494)
P("  anchor seasons: %d-%d   by setting: single %s / multi %s"
  % (OBS.season.min(), OBS.season.max(), F((OBS.depth == 1).sum()), F((OBS.depth >= 2).sum())))
for H in (1, 2, 3):
    s = OBS[OBS['has_t%d' % H]]
    P("  +%dy by setting: single-season %s  multi-season %s   (published %s / %s)"
      % (H, F((s.depth == 1).sum()), F((s.depth >= 2).sum()),
         F({1: 50442, 2: 42204, 3: 35872}[H]), F({1: 189500, 2: 147980, 3: 113081}[H])))

OBS['obs_id'] = ['MV_' + p + '_' + str(int(s)) for p, s in zip(OBS.pid, OBS.season)]
assert OBS.obs_id.is_unique
f = os.path.join(CORE, 's04_mv_observations.parquet')
OBS.to_parquet(f, index=False, compression='zstd')
P("saved s04_mv_observations.parquet  %.1f MB  %s x %d"
  % (os.path.getsize(f) / 1e6, F(len(OBS)), OBS.shape[1]))
LOG['output'] = {'rows': int(len(OBS)), 'cols': int(OBS.shape[1]),
                 'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()}
json.dump(LOG, open(os.path.join(LOGS, 's04_mv_observations.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
