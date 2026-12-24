#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_pool_from_pre_agg.py
==========================

Builds one final candidate-POOL CSV from one PRE-AGG CSV.

    RS1_3_FWD_PRE.csv   ->   this script   ->   FWD_RS1_3_RAW.csv

This script is SELF-CONTAINED and TRANSFERABLE. It reads exactly one file: the PRE CSV you
point it at. It needs no other PRE file, no source-data directory, no label or population
artefact, no tier/season/position lookup, no configuration file, no environment variable and
no part of the project it came from. Copy it anywhere and run it.

Everything the transformation needs is either
  (a) a value carried inside the PRE file, or
  (b) a frozen methodological constant defined in this file and documented in
      PRE_AGG_TO_POOL_HANDOFF.md.

WHAT YOU MAY CHANGE IN A PRE FILE BEFORE RUNNING THIS
-----------------------------------------------------
Only the VALUES of
  * football performance / statistical columns  (every column that is not structural --
    see STRUCTURAL_COLUMNS below; PRE_AGG_SCHEMA.csv marks them normalization_allowed=TRUE)
  * the market-value columns  mv_start_eur  and  mv_end_eur

You may NOT add, remove or rename columns, add or remove rows, change row order, filenames,
player membership, horizon membership, league, calendar season, research_season_index,
position/cohort, any structural value, or final_class.

REQUIREMENTS
------------
    Python 3.8+
    pandas
    numpy

IMPORTANT -- EXACT FLOAT REPRODUCIBILITY
----------------------------------------
PRE CSVs store doubles in shortest-round-trip text. pandas' default C float parser is fast
but not correctly rounded, so a value written by to_csv can read back as a DIFFERENT double.
This script therefore always reads PRE with float_precision='round_trip', and writes output
with encoding='utf-8-sig', lineterminator='\\n', index=False and the default float format.
If you write the normalized PRE yourself, use the same conventions.

USAGE
-----
    python build_pool_from_pre_agg.py RS1_3_FWD_PRE.csv  out/
    python build_pool_from_pre_agg.py ALL  out/  path/to/pre_agg/
    python build_pool_from_pre_agg.py --help
"""

import argparse
import re
import sys
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd

# ======================================================================================
# Frozen methodological constants.  These are RULES, not data. Every one of them is also
# written out in PRE_AGG_TO_POOL_HANDOFF.md, so a researcher never has to read this file.
# ======================================================================================

HORIZON_H = {'RS1': 1, 'RS1_2': 2, 'RS1_3': 3, 'RS1_5': 5}
POSITIONS = ['GK', 'DEF', 'MID', 'FWD']
TARGET = 'final_class'

#  Structural / metadata / exposure / target columns. EVERY other column in a PRE file is a
#  football statistic and is normalization-eligible.
STRUCTURAL_COLUMNS = {
    'wyscout_id', 'player', 'pre_row_ordinal',
    'season_tag', 'season_start_year', 'research_season_index',
    'league', 'tier', 'primary_position_raw', 'pos_row_coarse',
    'pos_horizon', 'pos_career_label', 'acc_clean_sheets',
    'minutes_played', 'matches_played', 'league_season_available_minutes',
    'birthday', 'height_cm_row', 'inj_days_out',
    'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
    'mv_start_eur', 'mv_end_eur', TARGET,
}

#  The four frozen positional pools, in canonical POOL column order.
POOLS = {
    'GK': ['Save rate, %', 'Prevented goals per 90', 'Conceded goals per 90',
           'xG against per 90', 'clean_sheet_rate', 'Passes per 90',
           'Accurate short / medium passes, %', 'Long passes per 90',
           'Average long pass length, m', 'Accurate long passes, %', 'Exits per 90',
           'Aerial duels won, %'],
    'DEF': ['PAdj Interceptions', 'PAdj Sliding tackles', 'Defensive duels per 90',
            'Defensive duels won, %', 'Shots blocked per 90', 'Aerial duels per 90',
            'Aerial duels won, %', 'Passes per 90', 'Accurate passes, %',
            'Progressive passes per 90', 'Accurate progressive passes, %',
            'Long passes per 90', 'Accurate long passes, %', 'Progressive runs per 90',
            'Goals per 90', 'xG per 90', 'xA per 90', 'Crosses per 90',
            'Accurate crosses, %', 'Touches in box per 90', 'Yellow cards per 90'],
    'MID': ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
            'Long passes per 90', 'Accurate long passes, %', 'Passes to penalty area per 90',
            'Crosses per 90', 'xA per 90', 'Assists per 90', 'Smart passes per 90',
            'Dribbles per 90', 'Successful dribbles, %', 'Progressive runs per 90',
            'xG per 90', 'Non-penalty goals per 90', 'Shots per 90',
            'Defensive duels per 90', 'Defensive duels won, %', 'PAdj Interceptions',
            'PAdj Sliding tackles', 'Aerial duels per 90', 'Aerial duels won, %',
            'Yellow cards per 90'],
    'FWD': ['Non-penalty goals per 90', 'xG per 90', 'Shots per 90', 'Shots on target, %',
            'Touches in box per 90', 'Offensive duels per 90', 'xA per 90', 'Assists per 90',
            'Passes to penalty area per 90', 'Crosses per 90', 'Dribbles per 90',
            'Successful dribbles, %', 'Progressive runs per 90', 'Aerial duels per 90',
            'Aerial duels won, %', 'Passes per 90', 'Accurate passes, %',
            'Defensive duels per 90', 'Defensive duels won, %', 'PAdj Interceptions',
            'Fouls suffered per 90'],
}

#  Percentage -> partner event-volume statistic. A percentage is aggregated by reconstructing
#  its numerator and denominator from the partner volume, NEVER by averaging percentages.
#  The partner is itself a normalizable football statistic in the same PRE file.
PCT_PARTNER = {
    'Save rate, %': 'Shots against per 90',
    'Shots on target, %': 'Shots per 90',
    'Accurate passes, %': 'Passes per 90',
    'Accurate long passes, %': 'Long passes per 90',
    'Accurate short / medium passes, %': 'Short / medium passes per 90',
    'Accurate progressive passes, %': 'Progressive passes per 90',
    'Accurate crosses, %': 'Crosses per 90',
    'Successful dribbles, %': 'Dribbles per 90',
    'Aerial duels won, %': 'Aerial duels per 90',
    'Defensive duels won, %': 'Defensive duels per 90',
}
#  Event-weighted average -> weight statistic (the long-pass correction).
AVG_WEIGHT = {'Average long pass length, m': 'Long passes per 90'}
#  The one rate whose denominator is matches played rather than a per-90 event volume.
RATE_DENOMINATOR = {'clean_sheet_rate': 'matches_played'}

#  Frozen common block.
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
KEY_AUDIT_BASE = ['wyscout_id', 'player', 'pos_horizon', 'pos_dominant_share',
                  'pos_label_mismatch', 'mv_observed_horizon']

#  Frozen professional trend sets: (POOL column name, source football statistic).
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

#  Tier definition, for reference only. The converter uses the `tier` value already present in
#  every PRE row and requires NO external tier file.
TIER1_LEAGUES = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1']
TIER2_LEAGUES = ['Eredivisie', 'Primeira Liga', 'Championship']

#  Coarse-position tie-break order for the horizon position.
POS_ORDER = {'GK': 0, 'DEF': 1, 'MID': 2, 'FWD': 3}

PRE_NAME_RE = re.compile(r'^(RS1(?:_[235])?)_(GK|DEF|MID|FWD)_PRE\.csv$')


def key_audit(H):
    return KEY_AUDIT_BASE + ['rs%d_calendar_year' % k for k in range(1, H + 1)]


def form_a(values):
    """Form A trend: last observed Research Season - mean(earlier observed Research Seasons).
    Null if fewer than two values or if any value is missing."""
    v = list(values)
    if len(v) < 2 or any(not np.isfinite(x) for x in v):
        return np.nan
    return float(v[-1] - np.mean(v[:-1]))


class PreAggError(Exception):
    """A readable, expected failure (bad file name, missing column, broken structure)."""


def parse_pre_name(path):
    """RS1_3_FWD_PRE.csv -> ('RS1_3', 'FWD')"""
    m = PRE_NAME_RE.match(Path(path).name)
    if not m:
        raise PreAggError(
            "unrecognised PRE file name %r.\n"
            "Expected <HORIZON>_<POSITION>_PRE.csv, where HORIZON is one of "
            "RS1, RS1_2, RS1_3, RS1_5 and POSITION is one of GK, DEF, MID, FWD.\n"
            "For example: RS1_3_FWD_PRE.csv" % Path(path).name)
    return m.group(1), m.group(2)


def read_pre(path):
    """Read a PRE CSV exactly. float_precision='round_trip' is REQUIRED for bit-exactness."""
    return pd.read_csv(path, encoding='utf-8-sig', float_precision='round_trip')


# ======================================================================================
# STAGE A -- consolidate PRE rows to one row per (player x Research Season)
# ======================================================================================

#  Private in-memory helper columns are prefixed '__'. They exist only inside the
#  consolidation step and never appear in any PRE or POOL file.
def consolidate(d, pos):
    """One row per (player, Research Season).

    PER90 / PAdj     : minutes-weighted,  sum(v*minutes) / sum(minutes where v non-null)
    PCT              : numerator/denominator reconstruction from the partner statistic
    AVG              : event-volume weighted by the weight statistic
    clean_sheet_rate : matches-weighted mean of the stored rate
    attributes       : from the highest-minutes row of the Research Season
    """
    d = d.sort_values(['wyscout_id', 'research_season_index', 'pre_row_ordinal'])
    d = d.reset_index(drop=True)
    KEY = ['wyscout_id', 'research_season_index']
    g = d.groupby(KEY, sort=False)
    out = pd.DataFrame(index=g.size().index)
    minutes = d['minutes_played'].astype(float)

    pool = POOLS[pos]
    stats = [c for c in d.columns if c not in STRUCTURAL_COLUMNS]
    pct_cols = [m for m in pool if m in PCT_PARTNER]
    avg_cols = [m for m in pool if m in AVG_WEIGHT]
    rate_cols = [m for m in pool if m in RATE_DENOMINATOR]
    p90 = sorted(m for m in stats
                 if m not in pct_cols and m not in avg_cols and m not in rate_cols)

    def wmean(cols, w):
        """Weighted mean over the rows of each Research Season. The whole frame is
        group-summed in one call so the summation order is canonical."""
        num = d[cols].mul(w, axis=0)
        den = d[cols].notna().mul(w, axis=0)
        num = num.assign(**{k: d[k] for k in KEY}).groupby(KEY, sort=False).sum(min_count=1)
        den = den.assign(**{k: d[k] for k in KEY}).groupby(KEY, sort=False).sum(min_count=1)
        return num / den.replace(0, np.nan)

    if p90:
        cons = wmean(p90, minutes)
        for m in p90:
            out[m] = cons[m]

    for m in avg_cols:
        wsrc = AVG_WEIGHT[m]
        out[m] = wmean([m], d[wsrc] * minutes / 90.0)[m]
        # stage-2 weight: consolidated partner per 90 x horizon minutes / 90
        out['__w90_' + m] = wmean([wsrc], minutes)[wsrc]

    if pct_cols:
        NUMD, DEND = {}, {}
        for m in pct_cols:
            dn = d[PCT_PARTNER[m]].astype(float) * minutes / 90.0
            NUMD[m] = d[m] / 100.0 * dn
            DEND[m] = dn.where(d[m].notna())
        NU = (pd.DataFrame(NUMD).assign(**{k: d[k] for k in KEY})
              .groupby(KEY, sort=False).sum(min_count=1))
        DE = (pd.DataFrame(DEND).assign(**{k: d[k] for k in KEY})
              .groupby(KEY, sort=False).sum(min_count=1))
        pctv = 100.0 * NU / DE.replace(0, np.nan)
        for m in pct_cols:
            out['__num_' + m] = NU[m]
            out['__den_' + m] = DE[m]
            out[m] = pctv[m]

    for m in rate_cols:
        dn = d[RATE_DENOMINATOR[m]].astype(float)
        NUM = (d[m] * dn).groupby([d[KEY[0]], d[KEY[1]]], sort=False).sum(min_count=1)
        DEN = dn.where(d[m].notna()).groupby([d[KEY[0]], d[KEY[1]]],
                                             sort=False).sum(min_count=1)
        out['__rnum_' + m] = NUM
        out['__rden_' + m] = DEN
        out[m] = NUM / DEN.replace(0, np.nan)

    out['season_minutes'] = g['minutes_played'].sum()
    out['season_matches'] = g['matches_played'].sum()
    out['season_avail_minutes'] = g['league_season_available_minutes'].sum()
    out['tier1_minutes'] = (d['minutes_played'].where(d['tier'] == 1, 0.0)
                            .groupby([d[KEY[0]], d[KEY[1]]], sort=False).sum())
    out['minutes_share'] = (out['season_minutes'] /
                            out['season_avail_minutes'].replace(0, np.nan)).clip(0, 1.05)

    prim = d.sort_values('minutes_played', ascending=False).drop_duplicates(KEY).set_index(KEY)
    for c in ['player', 'birthday', 'height_cm_row', 'tm_prior_paid_transfer_count',
              'tm_prior_max_fee_eur', 'mv_start_eur', 'mv_end_eur',
              'season_start_year', 'tier', 'inj_days_out']:
        out[c] = prim[c]
    out = out.rename(columns={'tier': 'tier_main'})
    return out.reset_index(), pct_cols, avg_cols, rate_cols


# ======================================================================================
# STAGE B -- horizon features, audit block, target
# ======================================================================================

def agg_percent(sub, m):
    num = sub['__num_' + m].sum(min_count=1)
    den = sub['__den_' + m].sum(min_count=1)
    if den is None or not np.isfinite(den) or den == 0:
        return np.nan
    return 100.0 * num / den


def agg_rate(sub, m):
    num = sub['__rnum_' + m].sum(min_count=1)
    den = sub['__rden_' + m].sum(min_count=1)
    if den is None or not np.isfinite(den) or den == 0:
        return np.nan
    return float(num / den)


def agg_wmean(sub, col, wcol='season_minutes'):
    v = sub[col].astype(float)
    w = sub[wcol].astype(float).where(v.notna())
    s = w.sum()
    if not np.isfinite(s) or s == 0:
        return np.nan
    return float((v.fillna(0) * w.fillna(0)).sum() / s)


def build_pool(pre_path, out_dir, quiet=False):
    """Transform one PRE CSV into its POOL CSV. Returns the output Path."""
    pre_path = Path(pre_path)
    out_dir = Path(out_dir)
    if not pre_path.is_file():
        raise PreAggError('PRE file not found: %s' % pre_path)
    hname, pos = parse_pre_name(pre_path)
    H = HORIZON_H[hname]
    pool = POOLS[pos]
    d = read_pre(pre_path)

    # ---- structural validation, with readable messages
    missing_struct = [c for c in ('wyscout_id', 'research_season_index', 'pre_row_ordinal',
                                  'minutes_played', 'matches_played',
                                  'league_season_available_minutes', 'tier', 'pos_row_coarse',
                                  'pos_horizon', 'pos_career_label', 'birthday',
                                  'height_cm_row', 'inj_days_out',
                                  'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
                                  'mv_start_eur', 'mv_end_eur', 'season_start_year', TARGET)
                      if c not in d.columns]
    if missing_struct:
        raise PreAggError('%s is missing required structural columns: %s'
                          % (pre_path.name, ', '.join(missing_struct)))
    need = [m for m in pool if m not in d.columns]
    if need:
        raise PreAggError('%s is missing %d required football-statistic columns: %s'
                          % (pre_path.name, len(need), ', '.join(need)))
    for m in pool:
        if m in PCT_PARTNER and PCT_PARTNER[m] not in d.columns:
            raise PreAggError('%s is missing the partner statistic %r, needed to aggregate %r'
                              % (pre_path.name, PCT_PARTNER[m], m))
        if m in AVG_WEIGHT and AVG_WEIGHT[m] not in d.columns:
            raise PreAggError('%s is missing the weight statistic %r, needed to aggregate %r'
                              % (pre_path.name, AVG_WEIGHT[m], m))
    if int(d['research_season_index'].max()) != H:
        raise PreAggError('%s: max research_season_index is %d but horizon %s requires %d'
                          % (pre_path.name, int(d['research_season_index'].max()), hname, H))
    if set(d['pos_horizon'].unique()) != {pos}:
        raise PreAggError('%s: pos_horizon must be %r throughout, found %s'
                          % (pre_path.name, pos, sorted(set(d['pos_horizon'].unique()))))
    bad_n = d.groupby('wyscout_id')['research_season_index'].nunique()
    if not (bad_n == H).all():
        raise PreAggError('%s: every player must contribute exactly %d Research Seasons; '
                          '%d players do not' % (pre_path.name, H, int((bad_n != H).sum())))

    panel, pct_cols, avg_cols, rate_cols = consolidate(d, pos)
    for m in avg_cols:
        panel['__w_' + m] = panel['__w90_' + m] * panel['season_minutes'] / 90.0
    pct_set, avg_set, rate_set = set(pct_cols), set(avg_cols), set(rate_cols)

    # ---- horizon position, recomputed from PRE and checked against the cohort label
    pm = (d.groupby(['wyscout_id', 'pos_row_coarse'])['minutes_played'].sum()
          .reset_index().rename(columns={'minutes_played': 'mins'}))
    pm = pm.merge(pm.groupby('wyscout_id')['mins'].sum().rename('tot'), on='wyscout_id')
    last = d[d['research_season_index'] == H]
    lm = (last.groupby(['wyscout_id', 'pos_row_coarse'])['minutes_played'].sum()
          .rename('mins_last').reset_index())
    pm = pm.merge(lm, on=['wyscout_id', 'pos_row_coarse'], how='left')
    pm['mins_last'] = pm['mins_last'].fillna(0)
    pm['_ord'] = pm['pos_row_coarse'].map(POS_ORDER)
    pm = pm.sort_values(['wyscout_id', 'mins', 'mins_last', '_ord'],
                        ascending=[True, False, False, True]).drop_duplicates('wyscout_id')
    pm['pos_dominant_share'] = pm['mins'] / pm['tot']
    posmap = pm.set_index('wyscout_id')[['pos_row_coarse', 'pos_dominant_share']]
    wrong = posmap[posmap['pos_row_coarse'] != pos]
    if len(wrong):
        raise PreAggError('%s: %d players do not resolve to %s by horizon minutes'
                          % (pre_path.name, len(wrong), pos))

    meta = d.drop_duplicates('wyscout_id').set_index('wyscout_id')[[TARGET, 'pos_career_label']]

    recs = []
    for wid, sub in panel.groupby('wyscout_id', sort=True):
        sub = sub.sort_values('research_season_index')
        r = {'wyscout_id': wid}
        r['player'] = sub.iloc[-1]['player']
        r['pos_horizon'] = pos
        r['pos_dominant_share'] = round(float(posmap.loc[wid, 'pos_dominant_share']), 6)
        yrs = list(sub['season_start_year'].astype(int).values)
        for k in range(1, H + 1):
            r['rs%d_calendar_year' % k] = int(yrs[k - 1])

        bd = pd.to_datetime(sub.iloc[0]['birthday'], errors='coerce')
        rs1_start = pd.Timestamp('%d-07-01' % int(sub.iloc[0]['season_start_year']))
        r['age_at_first_observed_rs'] = (round((rs1_start - bd).days / 365.25, 6)
                                         if pd.notna(bd) else np.nan)
        hmax = sub.loc[sub['season_minutes'].idxmax()]
        hgt = hmax['height_cm_row']
        r['height_cm'] = float(hgt) if pd.notna(hgt) and float(hgt) > 0 else np.nan

        tmin = float(sub['season_minutes'].sum())
        tavail = float(sub['season_avail_minutes'].sum())
        tmatch = float(sub['season_matches'].sum())
        r['minutes_share_horizon'] = round(min(tmin / tavail, 1.05), 6) if tavail > 0 else np.nan
        r['minutes_per_appearance_horizon'] = round(tmin / tmatch, 4) if tmatch > 0 else np.nan
        if H > 1:
            r['weakest_season_minutes_share_horizon'] = round(float(sub['minutes_share'].min()), 6)

        mv_seq = []
        for _, s in sub.iterrows():
            v = s['mv_end_eur']
            if pd.isna(v) or float(v) <= 0:
                v = s['mv_start_eur']
            mv_seq.append(float(v) if pd.notna(v) and float(v) > 0 else np.nan)
        r['mv_observed_horizon'] = int(len([v for v in mv_seq if np.isfinite(v)]))
        r['mv_log_last_horizon'] = (round(float(np.log(mv_seq[-1])), 6)
                                    if np.isfinite(mv_seq[-1]) else np.nan)

        ppt = sub.iloc[-1]['tm_prior_paid_transfer_count']
        r['prior_paid_transfers_horizon'] = float(ppt) if pd.notna(ppt) else np.nan
        pmf = sub.iloc[-1]['tm_prior_max_fee_eur']
        r['prior_max_paid_transfer_fee_log_horizon'] = (
            round(float(np.log1p(float(pmf))), 6)
            if pd.notna(pmf) and float(pmf) >= 0 else np.nan)

        r['inj_days_out_horizon'] = float(sub['inj_days_out'].sum())

        t1 = float(sub['tier1_minutes'].sum())
        r['tier1_minutes_share_horizon'] = round(t1 / tmin, 6) if tmin > 0 else np.nan
        if H > 1:
            tf = int(sub.iloc[0]['tier_main'])
            tl = int(sub.iloc[-1]['tier_main'])
            r['tier_direction_horizon'] = (1 if (tf == 2 and tl == 1)
                                           else (-1 if (tf == 1 and tl == 2) else 0))

        for m in pool:
            if m in pct_set:
                r[m] = agg_percent(sub, m)
            elif m in avg_set:
                r[m] = agg_wmean(sub, m, '__w_' + m)
            elif m in rate_set:
                r[m] = agg_rate(sub, m)
            else:
                r[m] = agg_wmean(sub, m)

        if H > 1:
            for cname, src in TRENDS[pos]:
                seq = []
                for _, s in sub.iterrows():
                    if src in pct_set:
                        n_, d_ = s['__num_' + src], s['__den_' + src]
                        seq.append(100.0 * n_ / d_ if (pd.notna(d_) and d_ != 0) else np.nan)
                    elif src in rate_set:
                        n_, d_ = s['__rnum_' + src], s['__rden_' + src]
                        seq.append(n_ / d_ if (pd.notna(d_) and d_ != 0) else np.nan)
                    else:
                        seq.append(s[src])
                r[cname] = form_a(seq)
            r['minutes_share_trend_horizon'] = form_a(list(sub['minutes_share'].values))
            if len(mv_seq) >= 2 and np.isfinite(mv_seq[-1]) and np.isfinite(mv_seq[-2]):
                r['mv_recent_change_horizon'] = float(np.log(mv_seq[-1]) - np.log(mv_seq[-2]))
            else:
                r['mv_recent_change_horizon'] = np.nan
            if H > 2:
                earlier = [v for v in mv_seq[:-1] if np.isfinite(v)]
                r['mv_vs_prior_peak_horizon'] = (
                    float(np.log(mv_seq[-1]) - np.log(max(earlier)))
                    if (earlier and np.isfinite(mv_seq[-1])) else np.nan)
        recs.append(r)

    df = pd.DataFrame(recs)
    # the frozen audit label and target, carried in PRE, attached after X is complete
    df['pos_career_label'] = df['wyscout_id'].map(meta['pos_career_label'])
    df['pos_label_mismatch'] = (df['pos_horizon'] != df['pos_career_label']).astype(int)
    df[TARGET] = df['wyscout_id'].map(meta[TARGET])
    if int(df[TARGET].isna().sum()):
        raise PreAggError('%s: %d players have no final_class in PRE'
                          % (pre_path.name, int(df[TARGET].isna().sum())))

    common = COMMON_RS1 if H == 1 else COMMON_MULTI
    dev = []
    if H > 1:
        dev = [c for c, _ in TRENDS[pos]] + ['minutes_share_trend_horizon',
                                             'mv_recent_change_horizon']
        if H > 2:
            dev += ['mv_vs_prior_peak_horizon']
        dev += ['tier_direction_horizon']
    feat_cols = list(dict.fromkeys(common + pool + dev))
    cols = key_audit(H) + feat_cols + [TARGET]
    o = df[cols].copy().sort_values('wyscout_id').reset_index(drop=True)

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / ('%s_%s_RAW.csv' % (pos, hname))
    o.to_csv(out_path, index=False, encoding='utf-8-sig', lineterminator='\n')
    if not quiet:
        print('  %-20s ->  %-22s rows %5d   model features %3d'
              % (pre_path.name, out_path.name, len(o), len(feat_cols)))
    return out_path


EPILOG = textwrap.dedent("""\
    Accepted PRE file names (16 in total)
    -------------------------------------
      RS1_GK_PRE.csv     RS1_2_GK_PRE.csv    RS1_3_GK_PRE.csv    RS1_5_GK_PRE.csv
      RS1_DEF_PRE.csv    RS1_2_DEF_PRE.csv   RS1_3_DEF_PRE.csv   RS1_5_DEF_PRE.csv
      RS1_MID_PRE.csv    RS1_2_MID_PRE.csv   RS1_3_MID_PRE.csv   RS1_5_MID_PRE.csv
      RS1_FWD_PRE.csv    RS1_2_FWD_PRE.csv   RS1_3_FWD_PRE.csv   RS1_5_FWD_PRE.csv

    Output
    ------
      One CSV per input, written into OUT_DIR as <POSITION>_<HORIZON>_RAW.csv, e.g.
      RS1_3_FWD_PRE.csv -> OUT_DIR/FWD_RS1_3_RAW.csv. OUT_DIR is created if needed.

    Examples
    --------
      # one file (PRE_DIR is taken from the path you give)
      python build_pool_from_pre_agg.py pre_agg/RS1_3_FWD_PRE.csv  pool_out/

      # one file by bare name, telling the script where the PRE files live
      python build_pool_from_pre_agg.py RS1_3_FWD_PRE.csv  pool_out/  pre_agg/

      # all sixteen
      python build_pool_from_pre_agg.py ALL  pool_out/  pre_agg/

    Requirements
    ------------
      Python 3.8+, pandas, numpy. Nothing else: no project directory, no source data, no
      label file, no tier/season lookup, no config, no environment variable.

    Exact float reproducibility
    ---------------------------
      This script reads PRE with float_precision='round_trip' and writes CSV with
      encoding='utf-8-sig', lineterminator='\\n', index=False and the default float format.
      Use the same conventions when you write a normalized PRE, or results will differ in
      the last decimal place.
    """)


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='build_pool_from_pre_agg.py',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=textwrap.dedent("""\
            Build a final candidate-POOL CSV from a PRE-AGG CSV, using the frozen aggregation
            methodology. Reads only the PRE file you give it: no other PRE file and no other
            project data of any kind. See PRE_AGG_TO_POOL_HANDOFF.md for the full
            specification, including which PRE columns may be normalized."""),
        epilog=EPILOG)
    ap.add_argument('pre', metavar='PRE_FILE|ALL',
                    help="a PRE csv (path, or bare name together with PRE_DIR), or the literal "
                         "word ALL to process all 16 PRE files found in PRE_DIR")
    ap.add_argument('out_dir', metavar='OUT_DIR',
                    help='directory the POOL csv files are written to (created if needed)')
    ap.add_argument('pre_dir', metavar='PRE_DIR', nargs='?', default=None,
                    help='directory holding the PRE csv files. Required with ALL; with a '
                         'single file it defaults to that file\'s own directory')
    ap.add_argument('-q', '--quiet', action='store_true', help='suppress per-file output')
    args = ap.parse_args(argv)

    out_dir = Path(args.out_dir).expanduser()
    try:
        if args.pre.upper() == 'ALL':
            if args.pre_dir is None:
                ap.error('PRE_DIR is required when the first argument is ALL.\n'
                         '       example: build_pool_from_pre_agg.py ALL pool_out/ pre_agg/')
            pre_dir = Path(args.pre_dir).expanduser()
            if not pre_dir.is_dir():
                raise PreAggError('PRE_DIR is not a directory: %s' % pre_dir)
            names = ['%s_%s_PRE.csv' % (h, p)
                     for h in ['RS1', 'RS1_2', 'RS1_3', 'RS1_5'] for p in POSITIONS]
            paths = [pre_dir / n for n in names]
            absent = [p.name for p in paths if not p.is_file()]
            if absent:
                raise PreAggError('%d of the 16 PRE files are missing from %s:\n  %s'
                                  % (len(absent), pre_dir, '\n  '.join(absent)))
        else:
            cand = Path(args.pre).expanduser()
            if not cand.is_file() and args.pre_dir:
                cand = Path(args.pre_dir).expanduser() / args.pre
            paths = [cand]

        if not args.quiet:
            print('=' * 96)
            print('PRE -> POOL   (self-contained: the only files read are the PRE csv files)')
            print('=' * 96)
        total = 0
        for p in paths:
            build_pool(p, out_dir, quiet=args.quiet)
            total += 1
        if not args.quiet:
            print('')
            print('  %d POOL file(s) written to %s' % (total, out_dir.resolve()))
        return 0
    except PreAggError as exc:
        sys.stderr.write('\nERROR: %s\n\n' % exc)
        sys.stderr.write('Run  python %s --help  for usage.\n' % Path(sys.argv[0]).name)
        return 2


if __name__ == '__main__':
    sys.exit(main())
