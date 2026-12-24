# -*- coding: utf-8 -*-
"""STAGE 1 / s02 - consolidation to the (player, season) grain, eligibility and depth.

Applies the APPROVED aggregation rules of section 7.8 exactly, as reimplemented and verified
in measurement/revision9/p03_panel.py:
  accumulators      -> sum
  per-90 rates      -> minutes-weighted mean over the spells that carry a value
  average lengths   -> volume-weighted (passes / long passes) mean
  percentages       -> reconstructed from numerator and denominator, never averaged
No new aggregation rule is introduced. Eligible-competition filtering already happened in s01,
before any aggregation (section 2.3).

Then: the >=450-minute screen, the approved positional mapping with its career-carry resolution
order (section 2.5), and the qualifying-season depth structure of section 6.3.

Outputs
  data/_core/s02_player_seasons.parquet  one row per eligible (pid, season)
  data/_core/s02_depth.parquet           depth, slot season ids and real calendar gaps
READ-ONLY on every source.
"""
import os, sys, json, hashlib, datetime
import pandas as pd, numpy as np

STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's02_player_seasons.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'checks': []}
def chk(name, got, exp=None):
    ok = (exp is None) or (got == exp)
    LOG['checks'].append({'check': name, 'observed': int(got), 'expected': exp,
                          'status': 'MATCH' if ok else ('INFO' if exp is None else 'DIFF')})
    P("  %-32s %14s %s" % (name, F(got), '' if exp is None else
                           ('[expect %s]%s' % (F(exp), '' if ok else '  <-- DIFF'))))

X = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'))
P("spells in: %s x %d" % (F(len(X)), X.shape[1]))
META = ['pid', 'wy', 'tm_id', 'player_name', 'season', 'comp', 'club', 'tier', 'fmt',
        'season_start', 'season_end', 'src_file', 'minutes', 'matches', 'pos_primary',
        'pos_list', 'age', 'birthday', 'height', 'weight', 'foot', 'birth_country',
        'passport_country', 'contract_expires', 'on_loan', 'mv_start_eur', 'mv_start_date',
        'mv_end_eur', 'mv_end_date']
PERF = [c for c in X.columns if c not in META]
P("performance columns: %d" % len(PERF))

# ---------------------------------------------------------------- metric families (7.8)
ACC = ['Goals', 'Assists', 'xG', 'xA', 'Non-penalty goals', 'Head goals', 'Shots',
       'Yellow cards', 'Red cards', 'Conceded goals', 'Shots against', 'Clean sheets',
       'xG against', 'Prevented goals', 'Penalties taken']
PCT = [c for c in PERF if c.endswith(', %')]
AVG = ['Average pass length, m', 'Average long pass length, m']
PER90 = [c for c in PERF if c not in ACC and c not in PCT and c not in AVG]
SPECIAL = {'Goal conversion, %': 'Shots per 90', 'Shots on target, %': 'Shots per 90',
           'Save rate, %': 'Shots against per 90', 'Penalty conversion, %': 'Penalties taken',
           'Direct free kicks on target, %': 'Direct free kicks per 90'}
def partner(c):
    if c in SPECIAL: return SPECIAL[c]
    b = c[:-3]
    for p in ('Accurate ', 'Successful '):
        if b.startswith(p): b = b[len(p):]
    if b.endswith(' won'): b = b[:-4]
    return b[0].upper() + b[1:] + ' per 90'
PMAP = {c: partner(c) for c in PCT}
unpaired = [c for c, p in PMAP.items() if p not in X.columns]
P("families: ACC %d  PCT %d  AVG %d  PER90 %d   unpaired denominators: %s"
  % (len(ACC), len(PCT), len(AVG), len(PER90), unpaired))
assert not unpaired

# ---------------------------------------------------------------- consolidate
X['mn'] = X['minutes'].fillna(0.0)
K = [X['pid'], X['season']]
g = X.groupby(['pid', 'season'], sort=False)
out = {'minutes': g['mn'].sum(), 'matches': g['matches'].sum(min_count=1),
       'n_spells': g.size(), 'n_comps': g['comp'].nunique(), 'n_clubs': g['club'].nunique()}
for c in ACC:
    out[c] = g[c].sum(min_count=1)
for c in PER90:
    num = (X[c].fillna(0.0) * X['mn']).groupby(K).sum()
    den = (X[c].notna() * X['mn']).groupby(K).sum()
    out[c] = num / den.replace(0, np.nan)
for c in AVG:
    vol = (X['Long passes per 90'] if 'long' in c else X['Passes per 90']) * X['mn'] / 90.0
    num = (X[c].fillna(0.0) * vol.fillna(0.0)).groupby(K).sum()
    den = (X[c].notna() * vol).groupby(K).sum()
    out[c] = num / den.replace(0, np.nan)
for c in PCT:
    p = PMAP[c]
    den_row = X[p] if p in ACC else X[p] * X['mn'] / 90.0
    den_row = den_row.where(X[c].notna())
    num_row = X[c] / 100.0 * den_row
    dn = den_row.groupby(K).sum(min_count=1); nm = num_row.groupby(K).sum(min_count=1)
    out[c] = 100.0 * nm / dn.replace(0, np.nan)
    out['__den__' + c] = dn
for c in PERF:
    out['__src__' + c] = X[c].notna().groupby(K).max()
S = pd.DataFrame(out)
S['clean_sheet_rate'] = S['Clean sheets'] / S['matches'].replace(0, np.nan)
S['__src__clean_sheet_rate'] = S['__src__Clean sheets'] & (S['matches'] > 0)

# the player-season's representative spell: most minutes (the approved duplicate-record rule)
top = X.sort_values('mn').groupby(['pid', 'season']).tail(1).set_index(['pid', 'season'])
for c in ['pos_primary', 'pos_list', 'comp', 'club', 'tier', 'fmt', 'age', 'birthday',
          'height', 'weight', 'foot', 'birth_country', 'passport_country',
          'contract_expires', 'on_loan', 'mv_start_eur', 'mv_start_date',
          'mv_end_eur', 'mv_end_date', 'season_start', 'season_end', 'wy', 'tm_id',
          'player_name']:
    S[c] = top[c]
S['tier_best'] = X.groupby(['pid', 'season']).tier.min()
S['minutes_max_spell'] = X.groupby(['pid', 'season']).mn.max()
S = S.reset_index()
chk('consolidated_player_seasons', len(S), 589542)
chk('player_seasons_with_mv_end', int(S.mv_end_eur.notna().sum()))

# ---------------------------------------------------------------- eligibility
DEFS = set('CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB'.split())
MIDS = set('DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3 RMF LMF AMF LAMF RAMF'.split())
FWDS = set('LW RW LWF RWF CF SS'.split())
def coarse(p):
    if p is None or (isinstance(p, float) and np.isnan(p)): return None
    t = str(p).split(',')[0].strip()
    if t == 'GK': return 'GK'
    if t in DEFS: return 'DEF'
    if t in MIDS: return 'MID'
    if t in FWDS: return 'FWD'
    return None
E = S[S.minutes >= 450].copy()
chk('screened_player_seasons', len(E), 427782)
chk('screened_players', E.pid.nunique(), 112159)
E['pos_from'] = 'primary'
E['pos'] = E['pos_primary'].map(coarse)
u1 = int(E.pos.isna().sum())
E.loc[E.pos.isna(), 'pos_from'] = 'position_list'
E['pos'] = E['pos'].fillna(E['pos_list'].map(coarse))
u2 = int(E.pos.isna().sum())
E.loc[E.pos.isna(), 'pos_from'] = 'career_carry'
# SECTION 9 CORRECTION. The career carry previously took the player's LAST resolved season, which for
# an early unresolved season is a FUTURE one: the prediction-time positional group was then decided by
# information unavailable at the cutoff. The carry is now BACKWARD ONLY - the most recent resolved
# season at or before the season being resolved. Where nothing earlier resolves it, the position stays
# unresolved and the row is excluded, which the brief prefers to a future-dependent assignment.
E = E.sort_values(['pid', 'season']).reset_index(drop=True)
_prev_pos = E.pos.where(E.pos.notna()).groupby(E.pid).ffill()
_prev_season = E.season.where(E.pos.notna()).groupby(E.pid).ffill()
# ffill includes the current row, which is NaN exactly where the carry is needed, so it already means
# "the latest resolved season strictly before this one" on those rows
E['pos_carry_from_season'] = np.where(E.pos.isna(), _prev_season, np.nan)
E['pos'] = E.pos.fillna(_prev_pos)
u3 = int(E.pos.isna().sum())
# the previous, future-dependent behaviour, measured so the change can be reported
_fwd = E[E.pos.notna()].sort_values('season').groupby('pid').pos.last()
_fwd_season = E[E.pos.notna()].sort_values('season').groupby('pid').season.last()
_would_have = E.pid.map(_fwd)
chk('unresolved_after_primary', u1, 587)
chk('unresolved_after_position_list', u2, 587)
chk('unresolved_after_BACKWARD_career_carry', u3, 224)
chk('resolved_by_BACKWARD_career_carry', int((E.pos_from == 'career_carry').sum() - u3))
chk('rows_the_previous_FORWARD_carry_resolved_that_are_now_unresolved',
    int((E.pos.isna() & _would_have.notna()).sum()),
    )
LOG.setdefault('findings', []).append({
    'section': '9', 'issue': 'future-dependent positional carry',
    'before': 'the carry took the player\'s last resolved season, which may be later than the row',
    'after': 'the carry takes the latest resolved season at or before the row; otherwise excluded',
    'rows_now_unresolved': int(E.pos.isna().sum())})
E = E[E.pos.notna()].copy()
chk('ELIGIBLE_player_seasons', len(E), 427558)
chk('ELIGIBLE_players', E.pid.nunique(), 111935)
P("  by position: %s" % E.pos.value_counts().to_dict())

cc = E[E.pos_from == 'career_carry']
chk('career_carry_rows_total', len(cc))
chk('career_carry_from_a_LATER_season', int((cc.pos_carry_from_season > cc.season).sum()), 0)
LOG['career_carry_detail'] = cc[['pid', 'season', 'pos', 'pos_carry_from_season']].to_dict('records')

# ---------------------------------------------------------------- depth and slots (6.3)
E = E.sort_values(['pid', 'season']).reset_index(drop=True)
E['qual_rank'] = E.groupby('pid').cumcount() + 1
E['depth'] = E['qual_rank'].clip(upper=5).astype('int8')
E['n_qual_seasons_career'] = E.groupby('pid').pid.transform('size').astype('int16')
D = E[['pid', 'season', 'qual_rank', 'depth', 'n_qual_seasons_career', 'pos']].copy()
sl = E.groupby('pid').season
for k in range(1, 6):
    D['slot_s%d' % k] = (sl.shift(k - 1) if k > 1 else E['season']).astype('Int16')
# a slot only exists when that many qualifying seasons precede it
for k in range(2, 6):
    D.loc[D.qual_rank < k, 'slot_s%d' % k] = pd.NA
for k in range(1, 5):
    D['g%d' % k] = (D['slot_s%d' % k].astype('Float32') - D['slot_s%d' % (k + 1)].astype('Float32'))
D['n_obs_seasons'] = D[['slot_s%d' % k for k in range(1, 6)]].notna().sum(axis=1).astype('int8')
D['span_years'] = (D['slot_s1'].astype('Float32') - D[['slot_s%d' % k for k in range(1, 6)]]
                   .astype('Float32').min(axis=1))
D['n_gap_years'] = (D['span_years'] - (D['n_obs_seasons'] - 1)).astype('Float32')
chk('depth_rows', len(D), len(E))
chk('depth_1', int((D.depth == 1).sum())); chk('depth_2', int((D.depth == 2).sum()))
chk('depth_3', int((D.depth == 3).sum())); chk('depth_4', int((D.depth == 4).sum()))
chk('depth_5', int((D.depth == 5).sum()))
chk('rows_with_a_real_calendar_gap', int((D.n_gap_years > 0).sum()))
assert int((D.n_obs_seasons != D.depth).sum()) == 0

for p, o in (('s02_player_seasons.parquet', E), ('s02_depth.parquet', D)):
    f = os.path.join(CORE, p); o.to_parquet(f, index=False, compression='zstd')
    P("saved %-30s %7.1f MB  %s x %d" % (p, os.path.getsize(f) / 1e6, F(len(o)), o.shape[1]))
    LOG.setdefault('outputs', {})[p] = {'rows': int(len(o)), 'cols': int(o.shape[1]),
                                        'bytes': int(os.path.getsize(f)),
                                        'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()}
json.dump(LOG, open(os.path.join(LOGS, 's02_player_seasons.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("\nchecks: %d MATCH, %d INFO, %d DIFF" %
  (sum(1 for c in LOG['checks'] if c['status'] == 'MATCH'),
   sum(1 for c in LOG['checks'] if c['status'] == 'INFO'), len(bad)))
for c in bad: P("  DIFF %s: observed %s expected %s" % (c['check'], c['observed'], c['expected']))
