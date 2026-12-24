# -*- coding: utf-8 -*-
"""STAGE 1 / s10 - the 32 logical datasets.

Four objective/version families x four positional groups x two history settings, exactly as approved:
no dataset per market-value horizon, none per destination target, none per feature-engineering
methodology.

Which season fills which slot (section 6.3: s1 is the NEWEST observed qualifying season of the input
window, s5 the oldest; an unobserved slot is empty and is never filled with a zero):
  classification A/B   s1 = research season H of the input window RS1..RSH, s2 = RS H-1, ...
  market value         s1 = the anchor season Y, s2.. = the preceding qualifying seasons
  destination          s1 = the SOURCE SPELL (section 3.4 truncates source performance at the
                       transfer, and the spell is that truncation), s2.. = the preceding qualifying
                       player-seasons. The grain difference between s1 and s2.. is intended and is
                       recorded in the manifest.

Each metric carries its own availability indicator; the three availability notions of section 8 are
distinguished where the source allows it - avail_ is VAL (a usable value is present).
No engineered feature of any kind is computed here: no trend, mean, volatility, development indicator
or ability block. The slots are raw.

Outputs: data/<objective>/<POS>_<setting>.parquet  (32 files) + manifests/datasets.csv
READ-ONLY on every source.
"""
import os, sys, json, hashlib, datetime
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
MEAS = os.path.join(ROOT, 'research', 'academic_research', 'full_research', 'feature_engineering',
                    'measurement', 'revision9')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
MAN  = os.path.join(STG, 'manifests')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's10_assemble.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'datasets': [], 'checks': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-46s %10s %s" % (n, F(g), '' if e is None else '[expect %s]%s'
                           % (F(e), '' if g == e else '  <-- DIFF')))

SET = json.load(open(os.path.join(MEAS, 'p04_sets.json'), encoding='utf-8'))['SET']
POSS = ['GK', 'DEF', 'MID', 'FWD']
for p in POSS: P("  metric set %-4s %d" % (p, len(SET[p])))
chk('distinct_metrics_over_the_four_sets', len(set().union(*[set(SET[p]) for p in POSS])), 81)
chk('total_metric_assignments', sum(len(SET[p]) for p in POSS), 231)

# the 36 destination targets (section 3.5); ATT is the operational name for FWD
TGT = {
 'GK': ['Conceded goals per 90', 'Shots against per 90', 'Exits per 90', 'Accurate passes, %',
        'Passes per 90', 'Forward passes per 90'],
 'DEF': ['Accurate passes, %', 'Progressive passes per 90', 'Passes per 90',
         'Forward passes per 90', 'Defensive duels per 90', 'Defensive duels won, %',
         'Aerial duels per 90', 'Aerial duels won, %', 'Interceptions per 90',
         'Sliding tackles per 90'],
 'MID': ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
         'Key passes per 90', 'Smart passes per 90', 'Progressive runs per 90',
         'Defensive duels per 90', 'Defensive duels won, %', 'Interceptions per 90',
         'Duels won, %'],
 'FWD': ['xG per 90', 'Goals per 90', 'Shots per 90', 'Touches in box per 90', 'xA per 90',
         'Key passes per 90', 'Dribbles per 90', 'Progressive runs per 90',
         'Offensive duels per 90', 'Offensive duels won, %']}
chk('destination_target_assignments', sum(len(v) for v in TGT.values()), 36)
chk('distinct_destination_target_names', len(set().union(*[set(v) for v in TGT.values()])), 25)

CTX_SEASON = ['minutes', 'matches', 'n_rows', 'n_comps', 'age', 'comp', 'tier', 'tier_best',
              'club', 'mv_end_eur', 'mv_start_eur']
CTX_STATIC = ['height', 'weight', 'foot', 'birth_country', 'passport_country', 'player_name']

def block(obs, panel, key_cols, slots, metrics, prefix_static=True, suffixed=None):
    """Attach the raw metric block. slots is a list of (k, [obs columns that key panel]) pairs.
    suffixed decides the column naming and must not be inferred from the number of slots in THIS
    call: the destination datasets attach slot s1 and slots s2..s5 in two calls, and s1 must still
    be named with its suffix."""
    out = obs.copy()
    if suffixed is None: suffixed = len(slots) > 1
    pk = panel.set_index(key_cols)
    for k, keycols in slots:
        idx = pd.MultiIndex.from_arrays([out[c] for c in keycols])
        sub = pk.reindex(idx)
        sfx = '_s%d' % k if suffixed else ''
        for m in metrics:
            v = sub[m].values if m in sub.columns else np.full(len(out), np.nan)
            out[m + sfx] = v.astype('float32')
            out['avail_' + m + sfx] = ~pd.isna(v)
        for c in CTX_SEASON:
            if c in sub.columns: out[c + sfx] = sub[c].values
        out['obs' + (sfx or '_s1')] = sub.index.get_level_values(-1) if False else out[keycols[-1]].values
    if prefix_static:
        first = slots[0][1]
        idx = pd.MultiIndex.from_arrays([out[c] for c in first])
        sub = pk.reindex(idx)
        for c in CTX_STATIC:
            if c in sub.columns: out[c] = sub[c].values
    return out

def save(obj, objective, pos, setting, extra=None):
    d = os.path.join(STG, 'data', objective); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, '%s_%s.parquet' % (pos, setting))
    obj = obj.loc[:, ~obj.columns.duplicated()]
    obj.to_parquet(f, index=False, compression='zstd')
    h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    rec = {'objective': objective, 'position': pos, 'setting': setting,
           'rows': int(len(obj)), 'cols': int(obj.shape[1]),
           'players': int(obj.pid.nunique()), 'bytes': os.path.getsize(f), 'sha256': h,
           'metric_columns': int(sum(1 for c in obj.columns
                                     if any(c == m or c.startswith(m + '_s') for m in SET[pos]))),
           'path': 'data/%s/%s_%s.parquet' % (objective, pos, setting)}
    if extra: rec.update(extra)
    LOG['datasets'].append(rec)
    P("    %-24s %-4s %-7s %9s rows x %4d cols  %6.1f MB"
      % (objective, pos, setting, F(len(obj)), obj.shape[1], os.path.getsize(f) / 1e6))
    return rec

# ================================================================ 1. classification A and B
U8P = pd.read_parquet(os.path.join(CORE, 's09_u8_rs_panel.parquet'))
CA = pd.read_parquet(os.path.join(CORE, 's05_classA_observations.parquet'))
CB = pd.read_parquet(os.path.join(CORE, 's08_classB_labels.parquet'))
CB = CB[(CB.version == 'B') & CB.pid.notna()].copy()
P("\n== classification ==")
chk('classification_A_observations', len(CA), 8404)
chk('classification_B_observations', len(CB))

# Version B's positional group: the same per-horizon rule as Version A (section 2.5 / 9), taken from
# the input window, so it is recomputed here from the panel rather than taken from the career label
R = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                    columns=['pid', 'season', 'comp', 'minutes', 'pos_primary'])
import re as _re
PM = {}
for c in ['GK']: PM[c] = 'GK'
for c in 'CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB'.split(): PM[c] = 'DEF'
for c in 'DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3 RMF LMF AMF LAMF RAMF'.split(): PM[c] = 'MID'
for c in 'LW RW LWF RWF CF SS'.split(): PM[c] = 'FWD'
def coarse(p):
    if p is None or (isinstance(p, float) and np.isnan(p)): return ''
    f0 = _re.split(r'[,/]', str(p).strip())[0].strip().upper()
    for c in (f0, _re.sub(r'\d+$', '', f0)):
        if c in PM: return PM[c]
    core = _re.sub(r'\d+$', '', f0)
    if len(core) > 2 and core[0] in 'LR': core = core[1:]
    if core in PM: return PM[core]
    if core == 'GK': return 'GK'
    if core.endswith(('WB', 'CB')) or core == 'B': return 'DEF'
    if core.endswith('MF'): return 'MID'
    return ''
U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
R = R[R.comp.isin(U8) & (R.minutes >= 450)].copy()
R['pos_row'] = R.pos_primary.map(coarse)
yr = R.groupby(['pid', 'season'], as_index=False).size()
yr['rs'] = yr.groupby('pid').season.rank(method='dense').astype(int)
R = R.merge(yr[['pid', 'season', 'rs']], on=['pid', 'season'], how='left')
ORD = {'GK': 0, 'DEF': 1, 'MID': 2, 'FWD': 3}
def pos_at(H):
    rh = R[R.rs <= H]
    pm = rh.groupby(['pid', 'pos_row']).minutes.sum().rename('m').reset_index()
    lm = rh[rh.rs == H].groupby(['pid', 'pos_row']).minutes.sum().rename('ml').reset_index()
    pm = pm.merge(lm, on=['pid', 'pos_row'], how='left')
    pm['ml'] = pm.ml.fillna(0); pm['_o'] = pm.pos_row.map(ORD)
    pm = (pm.sort_values(['pid', 'm', 'ml', '_o'], ascending=[True, False, False, True])
            .drop_duplicates('pid'))
    return dict(zip(pm.pid, pm.pos_row))
POSAT = {H: pos_at(H) for H in (1, 2, 3, 5)}
CB['pos'] = [POSAT[int(h)].get(p, '') for p, h in zip(CB.pid, CB.depth)]
chk('version_B_rows_without_a_horizon_position', int((CB.pos == '').sum()))
# the input window's research seasons, newest first
SL = yr.pivot_table(index='pid', columns='rs', values='season', aggfunc='first')
def slots_for(df, depthcol):
    for k in range(1, 6):
        df['slot_rs%d' % k] = np.nan
    for H in sorted(df[depthcol].unique()):
        m = df[depthcol] == H
        for k in range(1, 6):
            rs = int(H) - k + 1
            if rs >= 1 and rs in SL.columns:
                df.loc[m, 'slot_rs%d' % k] = df.loc[m, 'pid'].map(SL[rs]).values
    return df
CB = slots_for(CB, 'depth')
CA['depth_i'] = CA.depth.astype(int)
CA = slots_for(CA, 'depth_i')
for df in (CA, CB):
    for k in range(1, 6):
        df['rs_s%d' % k] = np.nan
for H in (1, 2, 3, 5):
    for df, col in ((CA, 'depth_i'), (CB, 'depth')):
        m = df[col] == H
        for k in range(1, 6):
            rs = H - k + 1
            if rs >= 1: df.loc[m, 'rs_s%d' % k] = rs

for name, df, dcol in (('classification_A', CA, 'depth_i'), ('classification_B', CB, 'depth')):
    for pos in POSS:
        for setting, sel in (('single', df[dcol] == 1), ('multi', df[dcol] >= 2)):
            o = df[(df.pos == pos) & sel].copy()
            if not len(o):
                P("    %-24s %-4s %-7s EMPTY" % (name, pos, setting)); continue
            nsl = 1 if setting == 'single' else 5
            o = block(o, U8P, ['pid', 'rs'],
                      [(k, ['pid', 'rs_s%d' % k]) for k in range(1, nsl + 1)], SET[pos])
            o['n_obs_seasons'] = o[['rs_s%d' % k for k in range(1, nsl + 1)]].notna().sum(axis=1)
            if nsl > 1:
                for k in range(1, 5):
                    o['g%d' % k] = (o['slot_rs%d' % k].astype('Float32')
                                    - o['slot_rs%d' % (k + 1)].astype('Float32'))
                o['span_years'] = (o['slot_rs1'].astype('Float32')
                                   - o[['slot_rs%d' % k for k in range(1, 6)]]
                                   .astype('Float32').min(axis=1))
                o['n_gap_years'] = o.span_years - (o.n_obs_seasons - 1)
            save(o, name, pos, setting, {'target': 'final_class', 'n_targets': 1})

# ================================================================ 2. market value
P("\n== market value ==")
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'))
D = pd.read_parquet(os.path.join(CORE, 's02_depth.parquet'))
MV = pd.read_parquet(os.path.join(CORE, 's04_mv_observations.parquet'))
MV = MV.merge(D[['pid', 'season'] + ['slot_s%d' % k for k in range(1, 6)]],
              on=['pid', 'season'], how='left', suffixes=('', '_d'))
chk('market_value_observations', len(MV))
for pos in POSS:
    for setting, sel in (('single', MV.depth == 1), ('multi', MV.depth >= 2)):
        o = MV[(MV.pos == pos) & sel].copy()
        nsl = 1 if setting == 'single' else 5
        o = block(o, E, ['pid', 'season'],
                  [(k, ['pid', 'slot_s%d' % k]) for k in range(1, nsl + 1)], SET[pos])
        o['n_obs_seasons'] = o[['slot_s%d' % k for k in range(1, nsl + 1)]].notna().sum(axis=1)
        if nsl > 1:
            for k in range(1, 5):
                o['g%d' % k] = (o['slot_s%d' % k].astype('Float32')
                                - o['slot_s%d' % (k + 1)].astype('Float32'))
            o['span_years'] = (o['slot_s1'].astype('Float32')
                               - o[['slot_s%d' % k for k in range(1, 6)]]
                               .astype('Float32').min(axis=1))
            o['n_gap_years'] = o.span_years - (o.n_obs_seasons - 1)
        save(o, 'market_value', pos, setting,
             {'targets': 'y_1,y_2,y_3', 'n_targets': 3,
              'with_t1': int(o.has_t1.sum()), 'with_t2': int(o.has_t2.sum()),
              'with_t3': int(o.has_t3.sum())})

# ================================================================ 3. destination performance
P("\n== destination performance ==")
SP = pd.read_parquet(os.path.join(CORE, 's09_spell_panel.parquet'))
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
A = A[A.in_primary_dataset].copy()
chk('admitted_arrivals', len(A))

# ---- SECTIONS 4 and 7: the destination CONTEXT, from club-level in-scope information --------------
# The ctx_ fields previously read comp / tier / tier_best / fmt / age off the arrival row, which s07
# takes from s06's representative fold. That representative is the competition carrying the most
# minutes in the CONSOLIDATED club-season, in scope or not, and it is chosen by the PLAYER's own
# minute distribution across that season. Both are wrong for a prediction-time field:
#   - 5 admitted destinations and 50 admitted sources were labelled with a competition outside the
#     approved scope (investigation k01, V5);
#   - which competition a player logged most minutes in is settled by how the season went, not by
#     anything knowable when he signed.
# The destination environment is a property of the CLUB's season, which is public when the transfer is
# agreed: the fixture list is known. It is therefore taken here from the club-season itself - the
# approved competition in which that club fielded the most minutes across its whole squad - and never
# from the individual's own record.
_S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                      columns=['season', 'club', 'comp', 'tier', 'fmt', 'minutes'])
sys.path.insert(0, os.path.join(STG, 'scripts'))
import clublib
_S1['club_key'] = _S1.club.map(clublib.club_key)
_CC = (_S1.groupby(['season', 'club_key', 'comp'], as_index=False)
       .agg(mn=('minutes', 'sum'), tier=('tier', 'first'), fmt=('fmt', 'first')))
CLUBREP = (_CC.sort_values('mn').groupby(['season', 'club_key']).tail(1)
           .set_index(['season', 'club_key'])[['comp', 'tier', 'fmt']]
           .rename(columns={'comp': 'club_comp', 'tier': 'club_tier', 'fmt': 'club_fmt'}))
CLUBREP['club_tier_best'] = _CC.groupby(['season', 'club_key']).tier.min()
A = A.join(CLUBREP.add_suffix('_dd'), on=['season_d', 'club_key_d'])
A = A.join(CLUBREP.add_suffix('_ss'), on=['season_s', 'club_key_s'])
chk('admitted arrivals whose destination club-season resolves a club-level competition',
    int(A.club_comp_dd.notna().sum()), len(A))
chk('  whose stored representative competition disagreed with it',
    int((A.club_comp_dd.notna() & (A.club_comp_dd != A.comp_d)).sum()))
chk('  whose stored representative SOURCE competition disagreed with it',
    int((A.club_comp_ss.notna() & (A.club_comp_ss != A.comp_s)).sum()))
chk('  whose stored destination tier disagreed with the club-level tier',
    int((A.club_tier_dd.astype('Float32') != A.tier_d.astype('Float32')).fillna(False).sum()))
A = A.merge(D[['pid', 'season'] + ['slot_s%d' % k for k in range(1, 6)]]
            .rename(columns={'season': 'season_s'}), on=['pid', 'season_s'], how='left')
# the targets: the 36 metrics measured on the DESTINATION spell
SPd = SP.set_index(['pid', 'season', 'club'])
didx = pd.MultiIndex.from_arrays([A.pid, A.season_d, A.club_d])
DST = SPd.reindex(didx)
U9_DROPPED = []
for pos in POSS:
    for setting, sel in (('single', A.depth <= 1), ('multi', A.depth >= 2)):
        m = (A.pos == pos) & sel
        o = A[m].copy()
        if not len(o):
            P("    %-24s %-4s %-7s EMPTY" % ('destination_performance', pos, setting)); continue
        nsl = 1 if setting == 'single' else 5
        # slot s1 is the SOURCE SPELL; slots s2.. are the preceding qualifying player-seasons
        o = block(o, SP, ['pid', 'season', 'club'], [(1, ['pid', 'season_s', 'club_s'])], SET[pos],
                  suffixed=(nsl > 1))
        if nsl > 1:
            o = block(o, E, ['pid', 'season'],
                      [(k, ['pid', 'slot_s%d' % k]) for k in range(2, 6)], SET[pos],
                      prefix_static=False, suffixed=True)
        d = DST[m.values]
        for t in TGT[pos]:
            o['y_' + t] = (d[t].values if t in d.columns
                           else np.full(len(o), np.nan)).astype('float32')
            o['avail_y_' + t] = ~pd.isna(o['y_' + t])
        o['dst_minutes'] = d['minutes'].values
        o['dst_matches'] = d['matches'].values
        # U9 (approved): an observation with no measurable value for ANY of its position's approved
        # targets cannot serve the prediction objective. These are destination spells in approved
        # competitions for which the source supplies minutes and matches but no event metrics at all
        # (Brazil Serie C, the Uzbek Super League, El Salvador Primera Division and similar). They are
        # excluded here rather than in s07 because target measurability is only known once the targets
        # have been attached.
        _nt = o[['avail_y_' + t for t in TGT[pos]]].sum(axis=1) == 0
        if int(_nt.sum()):
            P("    %-24s %-4s %-7s U9: dropped %d observation(s) with no measurable target"
              % ('destination_performance', pos, setting, int(_nt.sum())))
            d = d[(~_nt).values]
            o = o[~_nt].reset_index(drop=True)
        U9_DROPPED.append(int(_nt.sum()))
        # section 11: the destination ENVIRONMENT is known at the transfer and is part of the
        # question being asked - the objective is to forecast performance AT a specified club, not
        # without knowing where. These columns carry an explicit ctx_ prefix so their temporal
        # validity is established by provenance, not by reading a _d suffix.
        o['ctx_dst_club'] = o.club_d.values
        o['ctx_dst_club_level'] = o.club_level_d.values
        o['ctx_dst_competition'] = o.club_comp_dd.values
        o['ctx_dst_tier'] = o.club_tier_dd.values
        o['ctx_dst_tier_best'] = o.club_tier_best_dd.values
        o['ctx_dst_season_format'] = o.club_fmt_dd.values
        o['ctx_src_competition'] = o.club_comp_ss.values
        o['ctx_src_tier'] = o.club_tier_ss.values
        o['ctx_tier_change'] = (o.club_tier_dd.astype('Float32')
                                - o.club_tier_ss.astype('Float32')).values
        o['ctx_cross_calendar'] = (o.club_fmt_dd != o.club_fmt_ss).values
        o['ctx_same_club_family'] = o.same_club_family.values
        o['ctx_within_season'] = o.same_period.values
        o['ctx_is_return'] = o.is_return.values
        o['ctx_transfer_evidence'] = o.transfer_evidence.values
        o['ctx_mv_pre_transfer_eur'] = o.mv_pre_transfer_eur.values
        o['ctx_mv_pre_transfer_date'] = o.mv_pre_transfer_date.values
        o['ctx_mv_pre_transfer_lag_days'] = o.mv_pre_transfer_lag_days.values
        # the age carried by the SOURCE SPELL in the approved-scope panel, not by s06's representative
        # export row, which may belong to an excluded competition
        o['ctx_age_at_transfer'] = o['age_s1' if nsl > 1 else 'age'].values
        # the club-level lookup columns were working material for the ctx_ fields and carry no
        # meaning of their own in the dataset
        o = o.drop(columns=[c for c in o.columns if c.endswith(('_dd', '_ss'))])
        o['n_obs_seasons'] = (1 if nsl == 1 else
                              1 + o[['slot_s%d' % k for k in range(2, 6)]].notna().sum(axis=1))
        if nsl > 1:
            for k in range(1, 5):
                a = o['season_s'] if k == 1 else o['slot_s%d' % k].astype('Float32')
                o['g%d' % k] = a.astype('Float32') - o['slot_s%d' % (k + 1)].astype('Float32')
            o['span_years'] = (o['season_s'].astype('Float32')
                               - o[['slot_s%d' % k for k in range(2, 6)]]
                               .astype('Float32').min(axis=1).fillna(o.season_s))
            o['n_gap_years'] = o.span_years - (o.n_obs_seasons - 1)
        save(o, 'destination_performance', pos, setting,
             {'targets': '|'.join(TGT[pos]), 'n_targets': len(TGT[pos])})
chk('U9 destination observations dropped for having no measurable target', sum(U9_DROPPED))

M = pd.DataFrame(LOG['datasets'])
os.makedirs(MAN, exist_ok=True)
M.to_csv(os.path.join(MAN, 'datasets.csv'), index=False, encoding='utf-8-sig')
chk('DATASETS_WRITTEN', len(M), 32)
P("\n  total rows %s   total bytes %.1f MB" % (F(M.rows.sum()), M.bytes.sum() / 1e6))
json.dump(LOG, open(os.path.join(LOGS, 's10_assemble.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("checks: %d MATCH, %d DIFF" % (len(LOG['checks']) - len(bad), len(bad)))
