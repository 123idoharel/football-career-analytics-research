# -*- coding: utf-8 -*-
"""STAGE 1 / s05 - Career Classification, Version A: the frozen preliminary definition.

PRESERVED EXACTLY, from build_pre_model_raw_datasets.py and PRE_MODEL_RESEARCH_DESIGN.md:
  - the eight-league input universe (Top Five + Eredivisie, Primeira Liga, Championship);
  - the ROW-LEVEL 450-minute qualifying bar (not the shared population's summed-minutes screen);
  - the Research-Season clock: RS = dense rank of the player's own qualifying calendar years,
    so research time is not calendar time and real gaps survive;
  - the >=6 Research-Season eligibility and the frozen 2,101-player population;
  - the three-class label, identical for a player at every depth;
  - the per-horizon position: most minutes over RS<=H, ties by last-season minutes then GK>DEF>MID>FWD.
The fixed RS6-RS10 outcome window is the labels' own definition and is not recomputed here.

CHANGED, by the approved methodology: the raw metric sets are the approved GK 21 / DEF 71 / MID 71 /
FWD 68 (section 7), not the preliminary 39-name pools. Section 5.2 freezes the population, the outcome
definition and the research-season structure - not the metric list.

Output: data/_core/s05_classA_observations.parquet, one row per (player, depth).
READ-ONLY on every source.
"""
import os, sys, json, hashlib, datetime
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
Q1F  = os.path.join(ROOT, 'research', 'career_population_scope_audit', 'data',
                    'verify_q1_player_level.csv')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's05_classification_a.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'checks': [], 'findings': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-40s %10s %s" % (n, F(g), '' if e is None else '[expect %s]%s'
                           % (F(e), '' if g == e else '  <-- DIFF')))

U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
DEPTHS = [('RS1', 1), ('RS1_2', 2), ('RS1_3', 3), ('RS1_5', 5)]
EXPECTED_ROWS = {'RS1':   {'GK': 135, 'DEF': 795, 'MID': 681, 'FWD': 490},
                 'RS1_2': {'GK': 135, 'DEF': 804, 'MID': 664, 'FWD': 498},
                 'RS1_3': {'GK': 135, 'DEF': 801, 'MID': 658, 'FWD': 507},
                 'RS1_5': {'GK': 135, 'DEF': 812, 'MID': 655, 'FWD': 499}}

# ---------------------------------------------------------------- 1. population and identity
Q1 = pd.read_csv(Q1F, encoding='utf-8-sig')
chk('frozen_Q1_players', Q1.wyscout_id.nunique(), 2101)
cls = Q1.final_class.value_counts().to_dict()
P("  frozen class counts (the label file itself): %s" % cls)
LOG['frozen_class_counts'] = {k: int(v) for k, v in cls.items()}

X = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                    columns=None)
PIDMAP = X[['wy', 'pid']].drop_duplicates()
Q1['wy'] = Q1.wyscout_id.astype('Int64').astype(str)
Q1 = Q1.merge(PIDMAP, on='wy', how='left')
chk('Q1_players_without_a_pid_in_the_shared_population', int(Q1.pid.isna().sum()))
coll = Q1[Q1.pid.notna()].groupby('pid').wy.nunique()
chk('pids_serving_more_than_one_Q1_wyscout_id', int((coll > 1).sum()))
if int((coll > 1).sum()):
    LOG['findings'].append({'issue': 'two frozen Q1 identifiers collapse to one canonical player',
                            'pids': coll[coll > 1].index.tolist()})

# ---------------------------------------------------------------- 2. the universe substrate
U = X[X.comp.isin(U8)].copy()
chk('U8_spells', len(U)); chk('U8_competitions_present', U.comp.nunique(), 8)
R = U[U.minutes >= 450].copy()                     # row-level qualifying bar (frozen)
chk('U8_rows_clearing_the_450_minute_bar', len(R))
R = R[R.pid.isin(set(Q1.pid.dropna()))].copy()
chk('U8_qualifying_rows_for_the_frozen_population', len(R))
chk('frozen_players_with_qualifying_universe_rows', R.pid.nunique(), 2101)

# frozen coarse position, row level, from Primary position
POSMAP = {}
for c in ['GK']: POSMAP[c] = 'GK'
for c in 'CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB'.split(): POSMAP[c] = 'DEF'
for c in 'DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3 RMF LMF AMF LAMF RAMF'.split(): POSMAP[c] = 'MID'
for c in 'LW RW LWF RWF CF SS'.split(): POSMAP[c] = 'FWD'
import re as _re
def coarse(primary):
    if primary is None or (isinstance(primary, float) and np.isnan(primary)): return ''
    first = _re.split(r'[,/]', str(primary).strip())[0].strip().upper()
    for cand in (first, _re.sub(r'\d+$', '', first)):
        if cand in POSMAP: return POSMAP[cand]
    core = _re.sub(r'\d+$', '', first)
    if len(core) > 2 and core[0] in 'LR': core = core[1:]
    if core in POSMAP: return POSMAP[core]
    if core == 'GK': return 'GK'
    if core.endswith(('WB', 'CB')) or core == 'B': return 'DEF'
    if core.endswith('MF'): return 'MID'
    return ''
R['pos_row'] = R.pos_primary.map(coarse)
chk('rows_with_an_unresolved_coarse_position', int((R.pos_row == '').sum()), 0)

# Research-Season index: dense rank of the qualifying calendar year
yr = R.groupby(['pid', 'season'], as_index=False).size()
yr['rs'] = yr.groupby('pid').season.rank(method='dense').astype(int)
R = R.merge(yr[['pid', 'season', 'rs']], on=['pid', 'season'], how='left')
nrs = yr.groupby('pid').rs.max()
chk('players_with_fewer_than_6_research_seasons', int((nrs < 6).sum()), 0)
P("  research seasons per player: min %d  max %d  median %.0f"
  % (nrs.min(), nrs.max(), nrs.median()))
gaps = yr.sort_values(['pid', 'rs']).groupby('pid').season.diff()
chk('research_season_steps_that_skip_a_calendar_year', int((gaps > 1).sum()))

# ---------------------------------------------------------------- 3. aggregate to (pid, RS)
META = ['pid', 'wy', 'tm_id', 'player_name', 'season', 'comp', 'club', 'tier', 'fmt',
        'season_start', 'season_end', 'src_file', 'minutes', 'matches', 'pos_primary',
        'pos_list', 'age', 'birthday', 'height', 'weight', 'foot', 'birth_country',
        'passport_country', 'contract_expires', 'on_loan', 'mv_start_eur', 'mv_start_date',
        'mv_end_eur', 'mv_end_date', 'pos_row', 'rs']
PERF = [c for c in R.columns if c not in META]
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
R['mn'] = R.minutes.fillna(0.0)
K = [R['pid'], R['rs']]
g = R.groupby(['pid', 'rs'], sort=False)
out = {'minutes': g['mn'].sum(), 'matches': g['matches'].sum(min_count=1),
       'n_rows': g.size(), 'n_comps': g['comp'].nunique()}
for c in ACC: out[c] = g[c].sum(min_count=1)
for c in PER90:
    out[c] = ((R[c].fillna(0.0) * R['mn']).groupby(K).sum()
              / (R[c].notna() * R['mn']).groupby(K).sum().replace(0, np.nan))
for c in AVG:
    vol = (R['Long passes per 90'] if 'long' in c else R['Passes per 90']) * R['mn'] / 90.0
    out[c] = ((R[c].fillna(0.0) * vol.fillna(0.0)).groupby(K).sum()
              / (R[c].notna() * vol).groupby(K).sum().replace(0, np.nan))
for c in PCT:
    p = partner(c)
    den = (R[p] if p in ACC else R[p] * R['mn'] / 90.0).where(R[c].notna())
    num = R[c] / 100.0 * den
    out[c] = 100.0 * num.groupby(K).sum(min_count=1) / den.groupby(K).sum(min_count=1).replace(0, np.nan)
PAN = pd.DataFrame(out)
PAN['clean_sheet_rate'] = PAN['Clean sheets'] / PAN['matches'].replace(0, np.nan)
top = R.sort_values('mn').groupby(['pid', 'rs']).tail(1).set_index(['pid', 'rs'])
for c in ['season', 'comp', 'club', 'tier', 'age', 'height', 'weight', 'foot',
          'mv_end_eur', 'mv_start_eur', 'season_end', 'player_name']:
    PAN[c] = top[c]
PAN['tier_best'] = R.groupby(['pid', 'rs']).tier.min()
PAN = PAN.reset_index()
chk('player_research_season_rows', len(PAN))

# ---------------------------------------------------------------- 4. per-depth observations
ORD = {'GK': 0, 'DEF': 1, 'MID': 2, 'FWD': 3}
LAB = dict(zip(Q1.pid, Q1.final_class))
recs = []
for hname, H in DEPTHS:
    rh = R[R.rs <= H]
    pm = (rh.groupby(['pid', 'pos_row'])['mn'].sum().reset_index()
            .rename(columns={'mn': 'mins'}))
    tot = pm.groupby('pid').mins.sum().rename('tot')
    pm = pm.merge(tot, on='pid')
    lm = (rh[rh.rs == H].groupby(['pid', 'pos_row'])['mn'].sum()
          .rename('mins_last').reset_index())
    pm = pm.merge(lm, on=['pid', 'pos_row'], how='left')
    pm['mins_last'] = pm.mins_last.fillna(0); pm['_o'] = pm.pos_row.map(ORD)
    pm = (pm.sort_values(['pid', 'mins', 'mins_last', '_o'], ascending=[True, False, False, True])
            .drop_duplicates('pid'))
    pm['pos_dominant_share'] = pm.mins / pm.tot
    POS = pm.set_index('pid')[['pos_row', 'pos_dominant_share']]
    sub = PAN[PAN.rs <= H]
    n = sub.groupby('pid').size()
    assert int((n != H).sum()) == 0, 'horizon window violation at %s' % hname
    o = pd.DataFrame({'pid': sorted(sub.pid.unique())})
    o['depth_name'] = hname; o['depth'] = H
    o['pos'] = o.pid.map(POS.pos_row); o['pos_dominant_share'] = o.pid.map(POS.pos_dominant_share)
    o['final_class'] = o.pid.map(LAB)
    # slot convention of section 6.3: s1 is the MOST RECENT season of the input window
    sl = sub.pivot_table(index='pid', columns='rs', values='season', aggfunc='first')
    for k in range(1, 6):
        o['slot_s%d' % k] = o.pid.map(sl[H - k + 1]) if (H - k + 1) in sl.columns else pd.NA
    o['slot_rs1'] = H                                     # s1 is RS H
    recs.append(o)
    cnt = o.pos.value_counts().to_dict()
    chk('%s_observations' % hname, len(o), 2101)
    for p in ['GK', 'DEF', 'MID', 'FWD']:
        chk('%s_%s' % (hname, p), int(cnt.get(p, 0)), EXPECTED_ROWS[hname][p])
O = pd.concat(recs, ignore_index=True)
for k in range(1, 5):
    O['g%d' % k] = (O['slot_s%d' % k].astype('Float32') - O['slot_s%d' % (k + 1)].astype('Float32'))
O['n_obs_seasons'] = O[['slot_s%d' % k for k in range(1, 6)]].notna().sum(axis=1).astype('int8')
O['span_years'] = (O['slot_s1'].astype('Float32')
                   - O[['slot_s%d' % k for k in range(1, 6)]].astype('Float32').min(axis=1))
O['n_gap_years'] = O.span_years - (O.n_obs_seasons - 1)
O['cutoff_season'] = O['slot_s1']
O['setting'] = np.where(O.depth == 1, 'single', 'multi')
O['obs_id'] = ['CA_' + p + '_' + d for p, d in zip(O.pid, O.depth_name)]
assert O.obs_id.is_unique
chk('class_label_identical_across_depths',
    int((O.groupby('pid').final_class.nunique() == 1).sum()), 2101)
chk('total_classA_observations', len(O), 2101 * 4)
chk('rows_with_a_real_calendar_gap', int((O.n_gap_years > 0).sum()))

for p, obj in (('s05_classA_observations.parquet', O), ('s05_classA_rs_panel.parquet', PAN)):
    f = os.path.join(CORE, p); obj.to_parquet(f, index=False, compression='zstd')
    P("saved %-34s %6.1f MB  %s x %d" % (p, os.path.getsize(f) / 1e6, F(len(obj)), obj.shape[1]))
    LOG.setdefault('outputs', {})[p] = {'rows': int(len(obj)), 'cols': int(obj.shape[1]),
                                        'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()}
json.dump(LOG, open(os.path.join(LOGS, 's05_classification_a.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("\nchecks: %d MATCH, %d DIFF" % (len(LOG['checks']) - len(bad), len(bad)))
for c in bad: P("  DIFF %s: observed %s expected %s" % (c['check'], c['observed'], c['expected']))
