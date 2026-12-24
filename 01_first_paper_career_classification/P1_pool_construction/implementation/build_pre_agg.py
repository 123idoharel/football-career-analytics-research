# -*- coding: utf-8 -*-
"""
build_pre_agg.py
================

Builds the canonical PRE-AGG substrate: **16 position x horizon CSV files**, one per final
candidate-pool file.

    RS1_3_FWD_PRE.csv   ->  (optional normalization)  ->  fixed aggregation  ->  FWD_RS1_3_RAW.csv

Each PRE file contains
  * ONLY the players whose frozen `pos_horizon` for that horizon is that position;
  * ONLY their Research-Season observations inside that horizon;
  * ONLY, and ALL, the information needed to reconstruct that one final POOL -- so the 16
    schemas deliberately differ in width.

Internal grain, preserved (never collapsed to one row per player):

    player x competition (league) x calendar season   (+ research_season_index)

THE NORMALIZATION CONTRACT, in one line:

    football performance / statistical values  ->  may be normalized   (natural names)
    market-value observations                  ->  may be normalized
    everything else                            ->  may not be normalized

Every football statistic is carried exactly ONCE under its natural name, and every one is
normalization-eligible -- including the statistics that serve only as a denominator or an
event-volume weight for another metric. There is no hidden immutable copy of any football
statistic anywhere in PRE.

The frozen target `final_class` and the career-wide audit position `pos_career_label` are
carried in PRE as non-feature, non-normalizable metadata, so that PRE -> POOL needs no label
artefact and no population-audit output.

THIS script is the construction stage and is run by us, not by the second researcher. It reads
Combined Data, the frozen Q1 label artefact and the tier artefact. The downstream converter
`build_pool_from_pre_agg.py` reads NOTHING but a PRE file.

OUTPUT (the only place this script writes):
  research/academic_research/data/pre_agg/
      {RS1,RS1_2,RS1_3,RS1_5}_{GK,DEF,MID,FWD}_PRE.csv     (16 files, canonical)
      PRE_AGG_SCHEMA.csv            one row per (PRE file, column)
      AGGREGATION_MANIFEST.csv      one row per (PRE file, final feature) -- 559 rows
      PRE_AGG_BUILD_AUDIT.md

Deterministic CSV: utf-8-sig, lineterminator '\\n', stable row and column order, default
shortest-round-trip float serialisation. NO normalization. NO model.
"""

import os
import re
import sys
import hashlib
import datetime

import numpy as np
import pandas as pd

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
WS = os.path.join(BASE, 'research', 'academic_research')
OUT = os.path.join(WS, 'data', 'pre_agg')
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
TIERS = os.path.join(BASE, 'tiers', 'league_tiers.csv')
Q1 = os.path.join(BASE, 'research', 'career_population_scope_audit', 'data',
                  'verify_q1_player_level.csv')
SPEC_X = os.path.join(WS, 'PRE_MODEL_RESEARCH_DESIGN.md')

os.makedirs(OUT, exist_ok=True)

TOP5 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1']
TIER2 = ['Eredivisie', 'Primeira Liga', 'Championship']
U8 = TOP5 + TIER2
SEASON_TAGS = ['15-16', '16-17', '17-18', '18-19', '19-20', '20-21',
               '21-22', '22-23', '23-24', '24-25', '25-26']
MIN_QUAL = 450
MIN_RESEARCH_SEASONS = 6
HORIZONS = [('RS1', 1), ('RS1_2', 2), ('RS1_3', 3), ('RS1_5', 5)]
POSITIONS = ['GK', 'DEF', 'MID', 'FWD']
EXPECTED_Q1 = {'N': 2101, 'Superstar': 74, 'Elite': 374, 'Regular': 1653}
EXPECTED_COHORT = {
    'RS1':   {'GK': 135, 'DEF': 795, 'MID': 681, 'FWD': 490},
    'RS1_2': {'GK': 135, 'DEF': 804, 'MID': 664, 'FWD': 498},
    'RS1_3': {'GK': 135, 'DEF': 801, 'MID': 658, 'FWD': 507},
    'RS1_5': {'GK': 135, 'DEF': 812, 'MID': 655, 'FWD': 499},
}

POSMAP = {}
for c in ['GK']:
    POSMAP[c] = 'GK'
for c in ['CB', 'LCB', 'RCB', 'LCB3', 'RCB3', 'LB', 'RB', 'LB5', 'RB5', 'LWB', 'RWB']:
    POSMAP[c] = 'DEF'
for c in ['DMF', 'LDMF', 'RDMF', 'CMF', 'LCMF', 'RCMF', 'LCMF3', 'RCMF3', 'RMF', 'LMF',
          'AMF', 'LAMF', 'RAMF']:
    POSMAP[c] = 'MID'
for c in ['LW', 'RW', 'LWF', 'RWF', 'CF', 'SS']:
    POSMAP[c] = 'FWD'

POSPCT = ["Primary position, %", "Secondary position, %", "Third position, %"]

TRENDS = {
    'GK': [('trend_save_rate', 'Save rate, %'),
           ('trend_clean_sheet_rate', 'clean_sheet_rate'),
           ('trend_avg_long_pass_length', 'Average long pass length, m'),
           ('trend_exits', 'Exits per 90')],
    'DEF': [('trend_padj_interceptions', 'PAdj Interceptions'),
            ('trend_aerial_won_pct', 'Aerial duels won, %'),
            ('trend_progressive_passes', 'Progressive passes per 90'),
            ('trend_xa', 'xA per 90'),
            ('trend_defensive_duels_won_pct', 'Defensive duels won, %')],
    'MID': [('trend_progressive_passes', 'Progressive passes per 90'),
            ('trend_xa', 'xA per 90'),
            ('trend_xg', 'xG per 90'),
            ('trend_padj_interceptions', 'PAdj Interceptions')],
    'FWD': [('trend_xg', 'xG per 90'),
            ('trend_touches_in_box', 'Touches in box per 90'),
            ('trend_xa', 'xA per 90'),
            ('trend_dribbles', 'Dribbles per 90')],
}

COMMON_RS1 = ['age_at_first_observed_rs', 'height_cm',
              'minutes_share_horizon', 'minutes_per_appearance_horizon',
              'mv_log_last_horizon',
              'prior_paid_transfers_horizon', 'prior_max_paid_transfer_fee_log_horizon',
              'inj_days_out_horizon', 'tier1_minutes_share_horizon']
COMMON_MULTI = ['age_at_first_observed_rs', 'height_cm',
                'minutes_share_horizon', 'minutes_per_appearance_horizon',
                'weakest_season_minutes_share_horizon', 'mv_log_last_horizon',
                'prior_paid_transfers_horizon', 'prior_max_paid_transfer_fee_log_horizon',
                'inj_days_out_horizon', 'tier1_minutes_share_horizon']

LOG = []


def P(msg=''):
    print(msg)
    LOG.append(msg)


def coarse_position(primary):
    if primary is None or (isinstance(primary, float) and np.isnan(primary)):
        return ''
    first = re.split(r'[,/]', str(primary).strip())[0].strip().upper()
    for cand in (first, re.sub(r'\d+$', '', first)):
        if cand in POSMAP:
            return POSMAP[cand]
    core = re.sub(r'\d+$', '', first)
    if len(core) > 2 and core[0] in 'LR':
        core = core[1:]
    if core in POSMAP:
        return POSMAP[core]
    if core == 'GK':
        return 'GK'
    if core.endswith(('WB', 'CB')) or core == 'B':
        return 'DEF'
    if core.endswith('MF'):
        return 'MID'
    if core.endswith(('WF', 'W')) or core in ('CF', 'SS'):
        return 'FWD'
    return ''


def read_pools():
    spec = open(SPEC_X, encoding='utf-8').read()
    pools = {}
    for nm, n in (('GK', 12), ('DEF', 21), ('MID', 23), ('FWD', 21)):
        blk = spec.split('### %s \u2014 %d' % (nm, n))[1].split('## Table C')[0].split('\n### ')[0]
        pools[nm] = [x.strip() for x in re.findall(r'^\|\s*`([^`]+)`', blk, re.M)]
        if len(pools[nm]) != n:
            raise SystemExit('FATAL: spec Table B %s has %d features, expected %d'
                             % (nm, len(pools[nm]), n))
    return pools


#  Frozen partner map (spec section 10.2). A percentage is aggregated by reconstructing its
#  numerator and denominator from the partner event volume -- never by averaging percentages.
PCT_PARTNER_SPECIAL = {"Goal conversion, %": "Shots per 90",
                       "Shots on target, %": "Shots per 90",
                       "Save rate, %": "Shots against per 90",
                       "Penalty conversion, %": "Penalties taken",
                       "Direct free kicks on target, %": "Direct free kicks per 90"}


def pct_partner(p, per90_cols):
    if p in PCT_PARTNER_SPECIAL:
        return PCT_PARTNER_SPECIAL[p]
    b = p.replace(', %', '')
    for pre in ('Accurate ', 'Successful '):
        if b.startswith(pre):
            b = b[len(pre):]
    b = re.sub(r' won$', '', b)
    for cand in (b[0].upper() + b[1:] + ' per 90', b + ' per 90'):
        if cand in per90_cols:
            return cand
    return None


def load_universe():
    P('=' * 100)
    P('STEP 1  LOAD THE 8-COMPETITION UNIVERSE')
    P('=' * 100)
    frames = []
    for lg in U8:
        for tg in SEASON_TAGS:
            path = os.path.join(CD, '%s %s.csv' % (lg, tg))
            if not os.path.exists(path):
                raise SystemExit('FATAL: missing Combined Data file %s' % path)
            #  DEFAULT float parser on purpose: the frozen golden build parsed Combined
            #  Data this way, so PRE must carry exactly the same doubles. (The PRE CSV
            #  itself is read back with float_precision='round_trip'.)
            d = pd.read_csv(path, encoding='utf-8-sig', low_memory=False)
            d['_league'] = lg
            d['_tier'] = 1 if lg in TOP5 else 2
            d['_year'] = 2000 + int(tg[:2])
            d['_tag'] = tg
            frames.append(d)
    raw = pd.concat(frames, ignore_index=True)
    raw.columns = [re.sub(r'\s*\n\s*', ' ', c).strip() for c in raw.columns]
    P('  universe rows: %d  columns: %d' % raw.shape)
    tiers = pd.read_csv(TIERS)
    tmap = {k: int(v) for k, v in zip(tiers['competition'], tiers['tier'])}
    for lg in U8:
        if tmap.get(lg) != (1 if lg in TOP5 else 2):
            raise SystemExit('FATAL: tier mapping disagrees with the frozen split for %s' % lg)
    P('  tier mapping verified against tiers/league_tiers.csv; the resulting `tier` value is')
    P('  frozen into every PRE row, so PRE -> POOL needs no tier artefact.')
    return raw


def build_substrate(raw):
    P('')
    P('=' * 100)
    P('STEP 2  QUALIFYING ROW SUBSTRATE, FROZEN COHORTS, FROZEN TARGET')
    P('=' * 100)
    q = pd.read_csv(Q1, encoding='utf-8-sig')
    q = q.rename(columns={q.columns[0]: 'wyscout_id'})
    vc = q['final_class'].value_counts()
    got = {'N': len(q), 'Superstar': int(vc.get('Superstar', 0)),
           'Elite': int(vc.get('Elite', 0)), 'Regular': int(vc.get('Regular', 0))}
    if got != EXPECTED_Q1:
        raise SystemExit('FATAL: Q1 totals disagree with the frozen expectation: %s' % got)
    P('  Q1 population and target verified: %s' % got)
    P('  final_class and pos_career_label are frozen into PRE as non-feature metadata, so the')
    P('  downstream converter needs no label artefact.')
    lab = q.set_index('wyscout_id')[['final_class', 'position']]
    ids = set(q['wyscout_id'])

    avail = (raw.groupby(['_league', '_year'])['Matches played'].max() * 90).rename('avail_min')
    qr = raw[(raw['Minutes played'] >= MIN_QUAL) & (raw['Wyscout id'].isin(ids))].copy()
    qr = qr.reset_index(drop=True)
    qr['pre_row_ordinal'] = np.arange(len(qr), dtype=np.int64)
    if qr['Wyscout id'].nunique() != EXPECTED_Q1['N']:
        raise SystemExit('FATAL: %d of %d Q1 players have qualifying rows'
                         % (qr['Wyscout id'].nunique(), EXPECTED_Q1['N']))
    qr['pos_row_coarse'] = qr['Primary position'].map(coarse_position)
    if int((qr['pos_row_coarse'] == '').sum()):
        raise SystemExit('FATAL: unresolved coarse position on eligible rows')
    yr = qr.groupby(['Wyscout id', '_year'], as_index=False).size()
    yr['rs'] = yr.groupby('Wyscout id')['_year'].rank(method='dense').astype(int)
    qr = qr.merge(yr[['Wyscout id', '_year', 'rs']], on=['Wyscout id', '_year'], how='left')
    if int(yr.groupby('Wyscout id')['rs'].max().min()) < MIN_RESEARCH_SEASONS:
        raise SystemExit('FATAL: a Q1 player has fewer than %d Research Seasons'
                         % MIN_RESEARCH_SEASONS)
    qr = qr.merge(avail.reset_index(), on=['_league', '_year'], how='left')
    qr = qr.sort_values('pre_row_ordinal').reset_index(drop=True)

    P('  qualifying rows (>= %d min, Q1 population): %d' % (MIN_QUAL, len(qr)))
    k = qr.groupby(['Wyscout id', '_league', '_year']).size()
    if int(k.max()) != 1:
        raise SystemExit('FATAL: PRE grain is not unique; max group size %d' % int(k.max()))
    P('  grain uniqueness (player, league, season) : UNIQUE (max group size 1)')
    g = qr.groupby(['Wyscout id', 'rs'])['_league'].nunique()
    P('  player-Research-Seasons spanning >1 league: %d of %d (%.2f%%)'
      % (int((g > 1).sum()), len(g), 100.0 * (g > 1).mean()))

    cohorts = {}
    for hname, H in HORIZONS:
        sub = qr[qr['rs'] <= H]
        pm = (sub.groupby(['Wyscout id', 'pos_row_coarse'])['Minutes played'].sum()
              .reset_index().rename(columns={'Minutes played': 'mins'}))
        last = sub[sub['rs'] == H]
        lm = (last.groupby(['Wyscout id', 'pos_row_coarse'])['Minutes played'].sum()
              .rename('mins_last').reset_index())
        pm = pm.merge(lm, on=['Wyscout id', 'pos_row_coarse'], how='left')
        pm['mins_last'] = pm['mins_last'].fillna(0)
        pm['_ord'] = pm['pos_row_coarse'].map({'GK': 0, 'DEF': 1, 'MID': 2, 'FWD': 3})
        pm = pm.sort_values(['Wyscout id', 'mins', 'mins_last', '_ord'],
                            ascending=[True, False, False, True])
        ties = (pm.groupby('Wyscout id')['mins'].transform('max') == pm['mins'])
        n_ties = int(pm[ties].groupby('Wyscout id').size().gt(1).sum())
        pm = pm.drop_duplicates('Wyscout id')
        cohorts[hname] = pm.set_index('Wyscout id')['pos_row_coarse']
        counts = {p: int((cohorts[hname] == p).sum()) for p in POSITIONS}
        if counts != EXPECTED_COHORT[hname]:
            raise SystemExit('FATAL: %s cohort counts %s != frozen %s'
                             % (hname, counts, EXPECTED_COHORT[hname]))
        P('  %-6s cohorts %s   ties %d  -> matches the canonical POOL exactly'
          % (hname, counts, n_ties))
    return qr, cohorts, lab


def column_plan(raw_cols, pools):
    """Per position: every football statistic the POOL needs, carried exactly once.

    That includes statistics which are only a denominator or an event-volume weight for
    another metric -- they are football values and are therefore normalization-eligible.
    """
    per90 = [c for c in raw_cols if c.endswith('per 90') or c.endswith('per 90.1')]
    padj = [c for c in raw_cols if c.startswith('PAdj')]
    avg = [c for c in raw_cols if c.lower().startswith('average')]
    pct = [c for c in raw_cols if '%' in c and c not in POSPCT]

    plan = {}
    for p in POSITIONS:
        pool = pools[p]
        metrics = list(pool)                       # pool order, clean_sheet_rate included
        ppct = [m for m in pool if m in pct]
        pavg = [m for m in pool if m in avg]
        partners, avg_w, extra = {}, {}, []
        for m in ppct:
            vp = pct_partner(m, per90)
            if vp is None or vp not in raw_cols:
                raise SystemExit('FATAL: no volume partner for `%s` (%s)' % (m, p))
            partners[m] = vp
            if vp not in metrics:
                metrics.append(vp)
                extra.append(vp)
        for m in pavg:
            w = 'Long passes per 90' if m == 'Average long pass length, m' else 'Passes per 90'
            if w not in raw_cols:
                raise SystemExit('FATAL: missing AVG weight for `%s` (%s)' % (m, p))
            avg_w[m] = w
            if w not in metrics:
                metrics.append(w)
                extra.append(w)
        for cname, src in TRENDS[p]:
            if src not in metrics:
                raise SystemExit('FATAL: %s trend source `%s` (%s) not carried' % (p, src, cname))
        src_missing = [m for m in metrics if m != 'clean_sheet_rate' and m not in raw_cols]
        if src_missing:
            raise SystemExit('FATAL: %s metrics absent from Combined Data: %s' % (p, src_missing))
        plan[p] = dict(metrics=metrics, pct=ppct, avg=pavg, padj=[m for m in pool if m in padj],
                       partners=partners, avg_w=avg_w, extra=extra,
                       has_csr=('clean_sheet_rate' in pool))
    return plan


def build_one(qr, cohorts, lab, hname, H, pos, plan):
    pl = plan[pos]
    members = cohorts[hname]
    members = set(members[members == pos].index)
    d = qr[(qr['Wyscout id'].isin(members)) & (qr['rs'] <= H)].copy()
    d = d.sort_values(['Wyscout id', 'rs', 'pre_row_ordinal']).reset_index(drop=True)

    out = pd.DataFrame(index=d.index)
    # ---- IDENTIFIER
    out['wyscout_id'] = d['Wyscout id'].astype(np.int64)
    out['player'] = d['Player'].astype(str)
    out['pre_row_ordinal'] = d['pre_row_ordinal'].astype(np.int64)
    # ---- TIME_INDEX
    out['season_tag'] = d['_tag'].astype(str)
    out['season_start_year'] = d['_year'].astype(np.int32)
    out['research_season_index'] = d['rs'].astype(np.int32)
    # ---- CONTEXT
    out['league'] = d['_league'].astype(str)
    out['tier'] = d['_tier'].astype(np.int32)
    out['primary_position_raw'] = d['Primary position'].astype(str)
    out['pos_row_coarse'] = d['pos_row_coarse'].astype(str)
    # ---- AUDIT (immutable, never a predictor)
    out['pos_horizon'] = pos
    out['pos_career_label'] = d['Wyscout id'].map(lab['position']).astype(str)
    # ---- CONSTRUCTION_ONLY exposure / profile
    out['minutes_played'] = d['Minutes played'].astype(float)
    out['matches_played'] = d['Matches played'].astype(float)
    out['league_season_available_minutes'] = d['avail_min'].astype(float)
    out['birthday'] = pd.to_datetime(d['Birthday'], errors='coerce').dt.strftime('%Y-%m-%d')
    out['height_cm_row'] = pd.to_numeric(d['Height'], errors='coerce').astype(float)
    out['inj_days_out'] = pd.to_numeric(d['inj_days_out'], errors='coerce').astype(float)
    out['tm_prior_paid_transfer_count'] = pd.to_numeric(
        d['tm_prior_paid_transfer_count'], errors='coerce').astype(float)
    out['tm_prior_max_fee_eur'] = pd.to_numeric(
        d['tm_prior_max_fee_eur'], errors='coerce').astype(float)
    # ---- ADJUSTABLE_MARKET_VALUE
    out['mv_start_eur'] = pd.to_numeric(d['mv_start_eur'], errors='coerce').astype(float)
    out['mv_end_eur'] = pd.to_numeric(d['mv_end_eur'], errors='coerce').astype(float)
    # ---- AUDIT: raw clean-sheet count, kept for verification only (GK files)
    if pl['has_csr']:
        out['acc_clean_sheets'] = pd.to_numeric(d['Clean sheets'], errors='coerce').astype(float)
    # ---- ADJUSTABLE_PROFESSIONAL_METRIC: every football statistic, exactly once, under its
    #      NATURAL Wyscout name. No implementation prefix appears in the handed-off CSVs; the
    #      normalization contract lives in PRE_AGG_SCHEMA.csv.
    for m in pl['metrics']:
        if m == 'clean_sheet_rate':
            cs = pd.to_numeric(d['Clean sheets'], errors='coerce').astype(float)
            mp = out['matches_played']
            out['clean_sheet_rate'] = (cs / mp.replace(0, np.nan)).astype(float)
        else:
            out[m] = pd.to_numeric(d[m], errors='coerce').astype(float)
    #      a football-statistic name must never collide with a structural column name
    clash = [m for m in pl['metrics'] if m in STRUCTURAL_COLUMNS]
    if clash:
        raise SystemExit('FATAL: football statistic name collides with a structural column: %s'
                         % clash)
    # ---- TARGET, carried unchanged, never a predictor
    out['final_class'] = d['Wyscout id'].map(lab['final_class']).astype(str)

    # ---- guards
    allowed_structural = {'pos_horizon', 'pos_career_label', 'final_class'}
    banned = ['_horizon', 'trend_', 'pos_dominant_share', 'pos_label_mismatch',
              'pctile', 'percentile', '_rank']
    bad = [c for c in out.columns
           if c not in allowed_structural and any(b in c for b in banned)]
    if bad:
        raise SystemExit('FATAL anti-shortcut: %s %s PRE carries %s' % (hname, pos, bad))
    if out[['final_class', 'pos_career_label']].isna().any().any():
        raise SystemExit('FATAL: %s %s PRE has a missing target or career label' % (hname, pos))
    if out['wyscout_id'].nunique() != EXPECTED_COHORT[hname][pos]:
        raise SystemExit('FATAL: %s %s PRE has %d players, expected %d'
                         % (hname, pos, out['wyscout_id'].nunique(),
                            EXPECTED_COHORT[hname][pos]))
    nrs = out.groupby('wyscout_id')['research_season_index'].nunique()
    if not (nrs == H).all():
        raise SystemExit('FATAL: %s %s PRE: a player does not contribute exactly %d Research '
                         'Seasons' % (hname, pos, H))
    if int(out['research_season_index'].max()) != H:
        raise SystemExit('FATAL: %s %s PRE: Research Season beyond the horizon' % (hname, pos))
    return out


def write_csv(df, path):
    df.to_csv(path, index=False, encoding='utf-8-sig', lineterminator='\n')


# ======================================================================================
# schema
# ======================================================================================

#  The 24 structural / metadata / exposure / target column names. Everything else in a PRE
#  file is a football statistic. The converter uses exactly this rule.
STRUCTURAL_COLUMNS = {
    'wyscout_id', 'player', 'pre_row_ordinal',
    'season_tag', 'season_start_year', 'research_season_index',
    'league', 'tier', 'primary_position_raw', 'pos_row_coarse',
    'pos_horizon', 'pos_career_label', 'acc_clean_sheets',
    'minutes_played', 'matches_played', 'league_season_available_minutes',
    'birthday', 'height_cm_row', 'inj_days_out',
    'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
    'mv_start_eur', 'mv_end_eur', 'final_class',
}

ROLE = {}
for c in ['wyscout_id', 'player', 'pre_row_ordinal']:
    ROLE[c] = 'IDENTIFIER'
for c in ['season_tag', 'season_start_year', 'research_season_index']:
    ROLE[c] = 'TIME_INDEX'
for c in ['league', 'tier', 'primary_position_raw', 'pos_row_coarse']:
    ROLE[c] = 'CONTEXT'
for c in ['pos_horizon', 'pos_career_label', 'acc_clean_sheets']:
    ROLE[c] = 'AUDIT'
for c in ['minutes_played', 'matches_played', 'league_season_available_minutes', 'birthday',
          'height_cm_row', 'inj_days_out', 'tm_prior_paid_transfer_count',
          'tm_prior_max_fee_eur']:
    ROLE[c] = 'CONSTRUCTION_ONLY'
for c in ['mv_start_eur', 'mv_end_eur']:
    ROLE[c] = 'ADJUSTABLE_MARKET_VALUE'
ROLE['final_class'] = 'TARGET'

SRC = {
    'wyscout_id': 'Wyscout id', 'player': 'Player', 'pre_row_ordinal': '(source row order)',
    'season_tag': '(Combined Data file-name tag)',
    'season_start_year': '(Combined Data file-name tag)',
    'research_season_index': '(dense rank of the qualifying calendar year)',
    'league': '(Combined Data file name)', 'tier': 'frozen Tier 1 / Tier 2 split',
    'primary_position_raw': 'Primary position', 'pos_row_coarse': 'Primary position',
    'pos_horizon': '(frozen cohort label of this file)',
    'pos_career_label': 'frozen Q1 career-wide coarse position',
    'minutes_played': 'Minutes played', 'matches_played': 'Matches played',
    'league_season_available_minutes': 'max(Matches played) x 90 per league-season',
    'birthday': 'Birthday', 'height_cm_row': 'Height', 'inj_days_out': 'inj_days_out',
    'tm_prior_paid_transfer_count': 'tm_prior_paid_transfer_count',
    'tm_prior_max_fee_eur': 'tm_prior_max_fee_eur',
    'mv_start_eur': 'mv_start_eur', 'mv_end_eur': 'mv_end_eur',
    'acc_clean_sheets': 'Clean sheets', 'final_class': 'frozen Q1 target label',
}
BUILDS = {
    'wyscout_id': 'wyscout_id (audit); all grouping',
    'player': 'player (audit)',
    'pre_row_ordinal': '(stable row order and provenance only)',
    'season_tag': 'rsN_calendar_year (audit)',
    'season_start_year': 'rsN_calendar_year (audit); age_at_first_observed_rs',
    'research_season_index': 'horizon membership; every trend; '
                             'weakest_season_minutes_share_horizon',
    'league': 'optional normalization grouping (not consumed by PRE -> POOL)',
    'tier': 'tier1_minutes_share_horizon; tier_direction_horizon',
    'primary_position_raw': 'pos_row_coarse',
    'pos_row_coarse': 'pos_horizon (re-verification); pos_dominant_share',
    'pos_horizon': 'pos_horizon (audit); pos_label_mismatch; the file cohort identity',
    'pos_career_label': 'pos_label_mismatch (audit only)',
    'minutes_played': 'minutes_share_horizon; minutes_per_appearance_horizon; '
                      'weakest_season_minutes_share_horizon; minutes_share_trend_horizon; '
                      'pos_dominant_share; tier1_minutes_share_horizon; every PER90/PADJ and '
                      'every percentage denominator and event weight',
    'matches_played': 'minutes_per_appearance_horizon; clean_sheet_rate denominator',
    'league_season_available_minutes': 'minutes_share_horizon; '
                                       'weakest_season_minutes_share_horizon; '
                                       'minutes_share_trend_horizon',
    'birthday': 'age_at_first_observed_rs',
    'height_cm_row': 'height_cm',
    'inj_days_out': 'inj_days_out_horizon',
    'tm_prior_paid_transfer_count': 'prior_paid_transfers_horizon',
    'tm_prior_max_fee_eur': 'prior_max_paid_transfer_fee_log_horizon',
    'mv_start_eur': 'mv_log_last_horizon; mv_recent_change_horizon; mv_vs_prior_peak_horizon; '
                    'mv_observed_horizon  (fallback source)',
    'mv_end_eur': 'mv_log_last_horizon; mv_recent_change_horizon; mv_vs_prior_peak_horizon; '
                  'mv_observed_horizon  (primary source)',
    'acc_clean_sheets': '(verification only - NOT read by PRE -> POOL)',
    'final_class': 'final_class (copied into the POOL after X construction)',
}
NOTES = {
    'pre_row_ordinal': 'Immutable; provenance and stable ordering only. There is no tie on '
                       'maximum minutes within any player-Research-Season, so no context '
                       'selection depends on it.',
    'league_season_available_minutes': 'Frozen convention: max(Matches played) x 90 over ALL '
                                       'universe rows of that league-season, summed across the '
                                       'rows of a Research Season.',
    'tier': 'Frozen into every PRE row. Tier 1 = Premier League, La Liga, Serie A, Bundesliga, '
            'Ligue 1. Tier 2 = Eredivisie, Primeira Liga, Championship. No external tier file '
            'is needed by PRE -> POOL.',
    'pos_career_label': 'The frozen Q1 career-wide coarse position, carried so that '
                        'pos_label_mismatch needs no population artefact. AUDIT only: never a '
                        'predictor, never normalizable.',
    'final_class': 'THE FROZEN TARGET. Carried unchanged so PRE -> POOL needs no label '
                   'artefact. Never normalized, never a predictor, never used to construct any '
                   'feature; copied into the POOL only after the whole X vector exists.',
    'acc_clean_sheets': 'Raw clean-sheet count, retained for auditability. The professional '
                        'value is `clean_sheet_rate`; the converter uses that and never this '
                        'column, so a normalized rate cannot be bypassed by a raw copy.',
    'mv_end_eur': 'Within-Research-Season selection: mv_end_eur of the highest-minutes row, '
                  'falling back to mv_start_eur when null or <= 0. Both values are '
                  'normalizable; the fallback RULE is fixed.',
    'mv_start_eur': 'Fallback source for the within-Research-Season market-value selection.',
    'height_cm_row': 'The final height_cm is this value from the highest-minutes row of the '
                     'highest-total-minutes Research Season of the horizon.',
    'birthday': 'The final age is anchored to the RS1 season start (1 July of '
                'rs1_calendar_year), from the highest-minutes row of RS1.',
    'inj_days_out': 'Per player-season field; taken from the highest-minutes row within a '
                    'Research Season, then summed across the horizon.',
}


def build_schema(tables, plan, pools):
    rows = []
    for (hname, pos), df in tables.items():
        pl = plan[pos]
        fname = '%s_%s_PRE.csv' % (hname, pos)
        trend_of = {src: cname for cname, src in TRENDS[pos]}
        pool = pools[pos]
        for c in df.columns:
            if c not in STRUCTURAL_COLUMNS:
                m = c
                role, norm = 'ADJUSTABLE_PROFESSIONAL_METRIC', True
                if m == 'clean_sheet_rate':
                    fam, wdn = 'RATE (denominator matches_played)', 'matches_played'
                    src = 'Clean sheets / Matches played'
                elif m in pl['pct']:
                    fam = 'PCT'
                    wdn = '%s x minutes_played / 90' % pl['partners'][m]
                    src = m
                elif m in pl['avg']:
                    fam = 'AVG'
                    wdn = '%s x minutes_played / 90' % pl['avg_w'][m]
                    src = m
                elif m in pl['padj']:
                    fam, wdn, src = 'PADJ', 'minutes_played', m
                else:
                    fam, wdn, src = 'PER90', 'minutes_played', m
                roles = []
                if m in pool:
                    roles.append('final POOL feature')
                if m in trend_of:
                    roles.append(trend_of[m])
                partner_for = sorted([k for k, v in pl['partners'].items() if v == m] +
                                     [k for k, v in pl['avg_w'].items() if v == m])
                if partner_for:
                    roles.append('aggregation partner of ' + ', '.join(partner_for))
                builds = ' ; '.join(roles)
                note = ('Normalization-eligible like every other football statistic, including '
                        'where it serves as an aggregation partner.'
                        if partner_for else '')
                if m == 'clean_sheet_rate':
                    note = ('Professional GK rate. Canonical value = Clean sheets / Matches '
                            'played per PRE row; aggregated as a matches-weighted mean, which '
                            'reproduces the frozen sum(Clean sheets)/sum(Matches played) '
                            'bit-for-bit. Directly editable by normalization.')
                if m in pl['extra']:
                    note = ('Carried because this POOL needs it as an aggregation partner. It is '
                            'a football statistic, so it is normalization-eligible; it is not '
                            'itself a final POOL feature.')
            else:
                role = ROLE.get(c, 'CONSTRUCTION_ONLY')
                norm = (role == 'ADJUSTABLE_MARKET_VALUE')
                fam, wdn = '', ''
                builds = BUILDS.get(c, '')
                src = SRC.get(c, c)
                note = NOTES.get(c, '')
            rows.append(dict(
                pre_file=fname, position=pos, horizon=hname, column=c, role=role,
                normalization_allowed=bool(norm),
                model_feature=bool(role == 'ADJUSTABLE_PROFESSIONAL_METRIC' and
                                   (c in pool)),
                provider=('Transfermarkt' if c in ('mv_start_eur', 'mv_end_eur',
                                                   'tm_prior_paid_transfer_count',
                                                   'tm_prior_max_fee_eur', 'inj_days_out')
                          else ('frozen Q1 artefact'
                                if c in ('final_class', 'pos_career_label')
                                else ('project methodology' if c == 'tier' else 'Wyscout'))),
                source=src, dtype=str(df[c].dtype), aggregation_family=fam,
                denominator_or_weight=wdn, final_features=builds, notes=note))
    return pd.DataFrame(rows)


COMMON_SPEC = {
 'age_at_first_observed_rs': ('birthday ; season_start_year', 'horizon', 'anchor at RS1', '', '',
    '(1 July of rs1_calendar_year - birthday).days / 365.25, rounded to 6 dp; birthday from the '
    'highest-minutes row of RS1', False,
    'Identical across all four horizons. Never averaged, never rounded to an integer.'),
 'height_cm': ('height_cm_row ; minutes_played', 'horizon', 'context selection',
    'minutes_played', '',
    'height_cm_row of the highest-minutes row of the Research Season with the greatest total '
    'minutes in the horizon; null if <= 0', False, 'Frozen context-selection rule.'),
 'minutes_share_horizon': ('minutes_played ; league_season_available_minutes', 'horizon',
    'ratio of sums', '', 'league_season_available_minutes',
    'round(min(sum(minutes_played) / sum(league_season_available_minutes), 1.05), 6)', False,
    'The 1.05 clip is the frozen convention, applied to the horizon total.'),
 'minutes_per_appearance_horizon': ('minutes_played ; matches_played', 'horizon',
    'ratio of sums', '', 'matches_played',
    'round(sum(minutes_played) / sum(matches_played), 4)', False, ''),
 'weakest_season_minutes_share_horizon': (
    'minutes_played ; league_season_available_minutes ; research_season_index',
    'RS then horizon', 'min over Research Seasons', '', 'league_season_available_minutes',
    'per RS clip(sum(minutes)/sum(available), 0, 1.05); then round(min over horizon RS, 6)',
    False, 'Multi-season horizons only.'),
 'mv_log_last_horizon': ('mv_end_eur ; mv_start_eur ; minutes_played ; research_season_index',
    'RS then horizon', 'latest observation', '', '',
    'per RS take mv_end_eur of the highest-minutes row, falling back to mv_start_eur when null '
    'or <= 0; then round(log(value of the LAST horizon RS), 6)', True,
    'Null when the last horizon Research Season has no usable market value.'),
 'prior_paid_transfers_horizon': (
    'tm_prior_paid_transfer_count ; minutes_played ; research_season_index', 'horizon',
    'latest cumulative state', '', '',
    'tm_prior_paid_transfer_count of the highest-minutes row of the LAST horizon Research Season',
    False, 'Time-valid at that season cutoff; no future transfer can enter.'),
 'prior_max_paid_transfer_fee_log_horizon': (
    'tm_prior_max_fee_eur ; minutes_played ; research_season_index', 'horizon',
    'latest cumulative state', '', '',
    'round(log1p(tm_prior_max_fee_eur of the highest-minutes row of the LAST horizon Research '
    'Season), 6)', False, 'Cumulative running maximum at the same cutoff; 0 when none.'),
 'inj_days_out_horizon': ('inj_days_out ; minutes_played ; research_season_index',
    'RS then horizon', 'sum', '', '',
    'per RS take inj_days_out of the highest-minutes row; then sum over the horizon RS', False,
    'Per player-season field, not per club spell.'),
 'tier1_minutes_share_horizon': ('minutes_played ; tier', 'horizon', 'ratio of sums', '',
    'minutes_played',
    'round(sum(minutes_played where tier == 1) / sum(minutes_played), 6)', False,
    'Uses the `tier` already frozen in each PRE row; no external tier file.'),
 'minutes_share_trend_horizon': (
    'minutes_played ; league_season_available_minutes ; research_season_index',
    'RS then horizon', 'Form A', '', '',
    'per RS clip(sum(minutes)/sum(available), 0, 1.05); then last - mean(earlier)', False,
    'Multi-season horizons only. Null if any horizon RS share is missing.'),
 'mv_recent_change_horizon': ('mv_end_eur ; mv_start_eur ; minutes_played ; research_season_index',
    'RS then horizon', 'log difference', '', '',
    'log(MV of last horizon RS) - log(MV of the immediately previous horizon RS)', True,
    'Multi-season horizons only. Null unless both are observed. Invariant to a constant '
    'multiplicative rescaling of all market values.'),
 'mv_vs_prior_peak_horizon': ('mv_end_eur ; mv_start_eur ; minutes_played ; research_season_index',
    'RS then horizon', 'log difference to peak', '', '',
    'log(MV of last horizon RS) - log(max MV over all EARLIER observed horizon RS)', True,
    'RS1-3 and RS1-5 only; identical to mv_recent_change_horizon at RS1-2.'),
 'tier_direction_horizon': ('tier ; minutes_played ; research_season_index', 'RS then horizon',
    'ordinal comparison', '', '',
    'main tier of the first horizon RS vs the last: +1 if 2->1, -1 if 1->2, else 0', False,
    'Multi-season horizons only. Literal encoding {+1, 0, -1}. Uses the frozen PRE `tier`.'),
}


def build_manifest(plan, pools):
    rows = []
    for hname, H in HORIZONS:
        for pos in POSITIONS:
            pl = plan[pos]
            fname = '%s_%s_PRE.csv' % (hname, pos)
            common = COMMON_RS1 if H == 1 else COMMON_MULTI
            dev = []
            if H > 1:
                dev = [c for c, _ in TRENDS[pos]] + ['minutes_share_trend_horizon',
                                                     'mv_recent_change_horizon']
                if H > 2:
                    dev += ['mv_vs_prior_peak_horizon']
                dev += ['tier_direction_horizon']
            order = list(dict.fromkeys(common + pools[pos] + dev))
            trend_src = dict(TRENDS[pos])
            for feat in order:
                if feat in COMMON_SPEC:
                    src, stage, fam, w, dn, formula, norm, note = COMMON_SPEC[feat]
                elif feat.startswith('trend_'):
                    sm = trend_src[feat]
                    if sm == 'clean_sheet_rate':
                        src = 'clean_sheet_rate ; matches_played ; research_season_index'
                        fam, w, dn = 'RATE then Form A', 'matches_played', 'matches_played'
                        formula = ('per RS sum(clean_sheet_rate * matches)/sum(matches); '
                                   'then last - mean(earlier)')
                    elif sm in pl['pct']:
                        src = ('%s ; %s ; minutes_played ; research_season_index'
                               % (sm, pl['partners'][sm]))
                        fam, w = 'PCT then Form A', ''
                        dn = '%s x minutes_played / 90' % pl['partners'][sm]
                        formula = ('per RS 100*sum(m/100*den)/sum(den where m non-null); '
                                   'then last - mean(earlier)')
                    elif sm in pl['avg']:
                        src = ('%s ; %s ; minutes_played ; research_season_index'
                               % (sm, pl['avg_w'][sm]))
                        fam = 'AVG then Form A'
                        w = '%s x minutes_played / 90' % pl['avg_w'][sm]
                        dn = ''
                        formula = 'per RS event-volume weighted mean; then last - mean(earlier)'
                    else:
                        src = '%s ; minutes_played ; research_season_index' % sm
                        fam, w, dn = 'PER90/PADJ then Form A', 'minutes_played', ''
                        formula = ('per RS sum(m*minutes)/sum(minutes where m non-null); '
                                   'then last - mean(earlier)')
                    stage, norm = 'RS then horizon', True
                    note = ('Frozen Form A on `%s`. No trend at RS1. Null if any horizon '
                            'Research-Season value is missing.' % sm)
                elif feat == 'clean_sheet_rate':
                    src = 'clean_sheet_rate ; matches_played'
                    stage, fam = 'RS then horizon', 'RATE'
                    w, dn = 'matches_played', 'matches_played'
                    formula = ('sum(clean_sheet_rate * matches_played) / '
                               'sum(matches_played) over the horizon')
                    norm = True
                    note = ('Professional GK metric and normalization-eligible. Under the '
                            'identity branch the stored rate is Clean sheets / Matches played '
                            'per row, and this matches-weighted mean reproduces the frozen '
                            'sum(Clean sheets)/sum(Matches played) bit-for-bit.')
                elif feat in pl['pct']:
                    src = '%s ; %s ; minutes_played' % (feat, pl['partners'][feat])
                    stage, fam, w = 'RS then horizon', 'PCT', ''
                    dn = '%s x minutes_played / 90' % pl['partners'][feat]
                    formula = ('per RS num=sum(m/100*den), den=sum(den where m non-null); '
                               'horizon 100*sum(num)/sum(den)')
                    norm = True
                    note = ('Denominator reconstruction, never an average of percentages. The '
                            'denominator comes from the NORMALIZABLE partner `%s`, so a '
                            'normalized partner is genuinely used.' % pl['partners'][feat])
                elif feat in pl['avg']:
                    src = '%s ; %s ; minutes_played' % (feat, pl['avg_w'][feat])
                    stage, fam = 'RS then horizon', 'AVG'
                    w = '%s x minutes_played / 90' % pl['avg_w'][feat]
                    dn = ''
                    formula = ('per RS sum(m*w)/sum(w where m non-null); horizon weighted by the '
                               'consolidated partner per 90 x horizon minutes / 90')
                    norm = True
                    note = ('Section 10.3 correction: weighted by LONG-pass volume, taken from '
                            'the normalizable partner `%s`.' % pl['avg_w'][feat])
                else:
                    src = '%s ; minutes_played' % feat
                    stage = 'RS then horizon'
                    fam = 'PADJ' if feat.startswith('PAdj') else 'PER90'
                    w, dn = 'minutes_played', ''
                    formula = ('per RS and then per horizon sum(v*w)/sum(w where v non-null), '
                               'w = minutes_played (RS) and summed RS minutes (horizon)')
                    norm, note = True, ''
                rows.append(dict(final_feature=feat, position=pos, horizon=hname,
                                 pre_file=fname, source_PRE_fields=src,
                                 aggregation_stage=stage, aggregation_family=fam,
                                 weight_field=w, denominator_field=dn, formula=formula,
                                 normalizable_source=bool(norm), notes=note))
    man = pd.DataFrame(rows)
    if len(man) != 559:
        raise SystemExit('FATAL: AGGREGATION_MANIFEST has %d rows, expected 559' % len(man))
    return man


def write_audit(tables, sch, man):
    L = []

    def A(s=''):
        L.append(s)
    A('# PRE-AGG build audit')
    A('')
    A('Generated %s by `scripts/build_pre_agg.py`.'
      % datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))
    A('')
    A('**16 position x horizon PRE CSV files, one per final candidate-pool file.**')
    A('**No normalization was applied. No model was trained.**')
    A('')
    A('## The normalization contract')
    A('')
    A('```')
    A('football performance / statistical value  (natural name)  ->  MAY be normalized')
    A('market-value observation                                ->  MAY be normalized')
    A('structure / metadata / exposure / context / target      ->  may NOT be normalized')
    A('```')
    A('')
    A('Every football statistic is carried exactly once under its natural name, and all of them are')
    A('normalization-eligible -- including those used only as a denominator or event weight.')
    A('There is no immutable copy of any football statistic in PRE.')
    A('')
    A('## Grain inside every PRE file')
    A('')
    A('```')
    A('player (wyscout_id) x competition (league) x calendar season (season_start_year)')
    A('  + research_season_index')
    A('```')
    A('')
    A('## The 16 canonical files')
    A('')
    A('| PRE file | Rows | Cols | Players | RS | Normalizable | Fixed | sha1 |')
    A('|---|---:|---:|---:|---|---:|---:|---|')
    for (hname, pos), df in tables.items():
        fn = '%s_%s_PRE.csv' % (hname, pos)
        s = sch[sch['pre_file'] == fn]
        rsl = sorted(df['research_season_index'].unique())
        h = hashlib.sha1(open(os.path.join(OUT, fn), 'rb').read()).hexdigest()[:16]
        A('| `%s` | %d | %d | %d | %s | %d | %d | `%s` |'
          % (fn, len(df), df.shape[1], df['wyscout_id'].nunique(),
             ','.join(str(x) for x in rsl),
             int(s['normalization_allowed'].sum()), int((~s['normalization_allowed']).sum()), h))
    A('')
    A('## Column roles across the 16 files')
    A('')
    A('| Role | Column instances | normalization_allowed |')
    A('|---|---:|---|')
    for r, g in sch.groupby('role'):
        A('| `%s` | %d | %s |' % (r, len(g), 'TRUE' if bool(g['normalization_allowed'].max())
                                  else 'FALSE'))
    A('')
    A('## Aggregation manifest')
    A('')
    A('`AGGREGATION_MANIFEST.csv` has **%d rows** = every MODEL_FEATURE slot of the 16 POOL '
      'files, each naming its PRE file and PRE source fields. **%d** have '
      '`normalizable_source = True`.' % (len(man), int(man['normalizable_source'].sum())))
    A('')
    A('## Build log')
    A('')
    A('```')
    for m in LOG:
        A(m)
    A('```')
    open(os.path.join(OUT, 'PRE_AGG_BUILD_AUDIT.md'), 'w', encoding='utf-8').write('\n'.join(L))


def main():
    t0 = datetime.datetime.now()
    pools = read_pools()
    P('  frozen pools read from the specification: GK %d · DEF %d · MID %d · FWD %d'
      % tuple(len(pools[p]) for p in POSITIONS))
    raw = load_universe()
    qr, cohorts, lab = build_substrate(raw)
    plan = column_plan(list(raw.columns), pools)
    P('')
    P('  per-position PRE football statistics (all normalization-eligible):')
    for p in POSITIONS:
        pl = plan[p]
        P('    %-4s %2d football statistics = %d pool metrics + %d partners not in the pool%s'
          % (p, len(pl['metrics']), len(pools[p]), len(pl['extra']),
             (' %s' % pl['extra']) if pl['extra'] else ''))

    P('')
    P('=' * 100)
    P('STEP 3  WRITE THE 16 CANONICAL POSITION x HORIZON PRE CSV FILES')
    P('=' * 100)
    tables = {}
    for hname, H in HORIZONS:
        for pos in POSITIONS:
            df = build_one(qr, cohorts, lab, hname, H, pos, plan)
            fn = '%s_%s_PRE.csv' % (hname, pos)
            write_csv(df, os.path.join(OUT, fn))
            tables[(hname, pos)] = df
            P('  %-18s rows %6d  cols %3d  players %4d  RS %s'
              % (fn, len(df), df.shape[1], df['wyscout_id'].nunique(),
                 ','.join(str(x) for x in sorted(df['research_season_index'].unique()))))

    sch = build_schema(tables, plan, pools)
    sch.to_csv(os.path.join(OUT, 'PRE_AGG_SCHEMA.csv'), index=False,
               encoding='utf-8-sig', lineterminator='\n')
    man = build_manifest(plan, pools)
    man.to_csv(os.path.join(OUT, 'AGGREGATION_MANIFEST.csv'), index=False,
               encoding='utf-8-sig', lineterminator='\n')
    P('')
    P('  PRE_AGG_SCHEMA.csv       : %d rows (one per PRE file x column)' % len(sch))
    P('  AGGREGATION_MANIFEST.csv : %d rows (one per PRE file x final feature)' % len(man))
    P('  normalizable column instances : %d of %d'
      % (int(sch['normalization_allowed'].sum()), len(sch)))
    write_audit(tables, sch, man)
    P('')
    P('=' * 100)
    P('PRE-AGG BUILD COMPLETE in %.1fs  ->  %s'
      % ((datetime.datetime.now() - t0).total_seconds(), OUT))
    P('=' * 100)


if __name__ == '__main__':
    main()
