# -*- coding: utf-8 -*-
"""
verify_pre_agg_roundtrip.py
===========================

Decisive validation of the 16-file PRE-AGG substrate.

  (A) COHORT ALIGNMENT. Each PRE file's player set, row grain and Research-Season set must
      match its corresponding golden POOL file exactly.
  (B) IDENTITY ROUND-TRIP. The POOL reconstructed by build_pool_from_pre_agg.py from one PRE
      file alone must reproduce the golden RAW file: schema, column order, row order, every
      value, every null location, the target, byte identity.
  (C) INDEPENDENT FAMILY CHECKS. Each construction family is recomputed here from PRE by a
      separate, hand-written code path -- not by calling the converter.
  (D) PRE COMPLETENESS and NECESSITY, per file.
  (E) LEAKAGE AUDIT on every PRE file.

Usage:
    python verify_pre_agg_roundtrip.py [RECON_DIR] [PRE_DIR]
"""

import os
import re
import sys
import io
import hashlib

import numpy as np
import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
WS = os.path.join(BASE, 'research', 'academic_research')
GOLD = os.path.join(WS, 'data', 'pre_model_raw')
RECON = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WS, 'data', 'pool_from_pre_agg')
PRE_DIR = sys.argv[2] if len(sys.argv) > 2 else os.path.join(WS, 'data', 'pre_agg')

HOR = [('RS1', 1), ('RS1_2', 2), ('RS1_3', 3), ('RS1_5', 5)]
POS = ['GK', 'DEF', 'MID', 'FWD']
TARGET = 'final_class'
TOL = 1e-12
EXP_ROWS = {'RS1': {'GK': 135, 'DEF': 795, 'MID': 681, 'FWD': 490},
            'RS1_2': {'GK': 135, 'DEF': 804, 'MID': 664, 'FWD': 498},
            'RS1_3': {'GK': 135, 'DEF': 801, 'MID': 658, 'FWD': 507},
            'RS1_5': {'GK': 135, 'DEF': 812, 'MID': 655, 'FWD': 499}}
EXP_FEAT = {'RS1': {'GK': 21, 'DEF': 30, 'MID': 32, 'FWD': 30},
            'RS1_2': {'GK': 29, 'DEF': 39, 'MID': 40, 'FWD': 38},
            'RS1_3': {'GK': 30, 'DEF': 40, 'MID': 41, 'FWD': 39},
            'RS1_5': {'GK': 30, 'DEF': 40, 'MID': 41, 'FWD': 39}}
EXP_CLASS = {'Superstar': 74, 'Elite': 374, 'Regular': 1653}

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

ok, fail = [], []


def chk(cond, good, bad):
    (ok if cond else fail).append(good if cond else bad)


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def audit_cols(H):
    return ['wyscout_id', 'player', 'pos_horizon', 'pos_dominant_share', 'pos_label_mismatch',
            'mv_observed_horizon'] + ['rs%d_calendar_year' % k for k in range(1, H + 1)]


PRE = {}
for h, H in HOR:
    for p in POS:
        PRE[(h, p)] = pd.read_csv(os.path.join(PRE_DIR, '%s_%s_PRE.csv' % (h, p)),
                                  encoding='utf-8-sig', float_precision='round_trip')

# ======================================================================================
# (A) cohort alignment
# ======================================================================================
print('=' * 112)
print('(A) COHORT ALIGNMENT   each PRE file vs its corresponding golden POOL')
print('=' * 112)
print('%-20s %7s %6s %8s %-14s %-9s %-10s %s'
      % ('PRE file', 'rows', 'cols', 'players', 'RS indices', 'cohort', 'grain', 'adj/immut'))
sch = pd.read_csv(os.path.join(PRE_DIR, 'PRE_AGG_SCHEMA.csv'), encoding='utf-8-sig')
for h, H in HOR:
    for p in POS:
        d = PRE[(h, p)]
        fn = '%s_%s_PRE.csv' % (h, p)
        g = pd.read_csv(os.path.join(GOLD, '%s_%s_RAW.csv' % (p, h)),
                        encoding='utf-8-sig', usecols=['wyscout_id'])
        same = sorted(d['wyscout_id'].unique().tolist()) == sorted(g['wyscout_id'].tolist())
        chk(same, '(A1) %s: cohort identical to the golden POOL (%d players)' % (fn, len(g)),
            '(A1) %s: COHORT DIFFERS from the golden POOL' % fn)
        chk(d['wyscout_id'].nunique() == EXP_ROWS[h][p],
            '(A2) %s: %d players' % (fn, d['wyscout_id'].nunique()),
            '(A2) %s: %d players, expected %d' % (fn, d['wyscout_id'].nunique(),
                                                  EXP_ROWS[h][p]))
        rsset = sorted(d['research_season_index'].unique().tolist())
        chk(rsset == list(range(1, H + 1)),
            '(A3) %s: Research Seasons %s exactly' % (fn, rsset),
            '(A3) %s: Research Seasons %s, expected 1..%d' % (fn, rsset, H))
        nrs = d.groupby('wyscout_id')['research_season_index'].nunique()
        chk(bool((nrs == H).all()),
            '(A4) %s: every player contributes exactly %d Research Seasons' % (fn, H),
            '(A4) %s: a player does not contribute exactly %d Research Seasons' % (fn, H))
        k = d.groupby(['wyscout_id', 'league', 'season_start_year']).size()
        grain_ok = int(k.max()) == 1
        chk(grain_ok, '(A5) %s: grain (player, league, season) unique' % fn,
            '(A5) %s: GRAIN NOT UNIQUE (max %d)' % (fn, int(k.max())))
        chk(set(d['pos_horizon'].unique()) == {p},
            '(A6) %s: single cohort label %s' % (fn, p),
            '(A6) %s: mixed pos_horizon' % fn)
        chk(len(d) >= d['wyscout_id'].nunique() * H,
            '(A7) %s: multi-competition Research Seasons preserved (%d rows >= %d)'
            % (fn, len(d), d['wyscout_id'].nunique() * H),
            '(A7) %s: rows collapsed below player x RS' % fn)
        s = sch[sch['pre_file'] == fn]
        print('%-20s %7d %6d %8d %-14s %-9s %-10s %d/%d'
              % (fn, len(d), d.shape[1], d['wyscout_id'].nunique(),
                 ','.join(str(x) for x in rsset), 'match' if same else 'DIFF',
                 'unique' if grain_ok else 'DUP',
                 int(s['normalization_allowed'].sum()), int((~s['normalization_allowed']).sum())))

# ======================================================================================
# (B) identity round-trip
# ======================================================================================
print()
print('=' * 112)
print('(B) IDENTITY ROUND-TRIP   PRE -> identity -> fixed aggregation   vs   golden RAW')
print('=' * 112)
print('%-22s %-7s %-8s %-7s %-10s %-8s %-7s %s'
      % ('POOL file', 'schema', 'roworder', 'nulls', 'maxdiff', 'intstr', 'bytes', 'rows/feat'))
maxdiff_report = {}
byte_identical = 0
for h, H in HOR:
    for p in POS:
        fn = '%s_%s_RAW.csv' % (p, h)
        gp, rp = os.path.join(GOLD, fn), os.path.join(RECON, fn)
        g = pd.read_csv(gp, encoding='utf-8-sig')
        r = pd.read_csv(rp, encoding='utf-8-sig')
        same_schema = list(g.columns) == list(r.columns)
        chk(same_schema, '(B1) %s: column names and order identical' % fn,
            '(B1) %s: SCHEMA DIFFERS' % fn)
        same_rows = (len(g) == len(r)) and (g['wyscout_id'].tolist() == r['wyscout_id'].tolist())
        chk(same_rows, '(B2) %s: row count, membership and order identical' % fn,
            '(B2) %s: ROW SET/ORDER DIFFERS' % fn)
        nullsame, maxdiff, intstr_ok = True, 0.0, True
        if same_schema and same_rows:
            for c in g.columns:
                a, b = g[c], r[c]
                if (a.isna() != b.isna()).any():
                    nullsame = False
                if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
                    m = a.notna() & b.notna()
                    if m.any():
                        maxdiff = max(maxdiff, float((a[m] - b[m]).abs().max()))
                else:
                    if not a.fillna('\x00').astype(str).equals(b.fillna('\x00').astype(str)):
                        intstr_ok = False
            for c in ['wyscout_id', 'player', 'pos_horizon', 'pos_label_mismatch',
                      'mv_observed_horizon', TARGET] + \
                     ['rs%d_calendar_year' % k for k in range(1, H + 1)]:
                if c in g.columns and not g[c].fillna('\x00').astype(str).equals(
                        r[c].fillna('\x00').astype(str)):
                    intstr_ok = False
        chk(nullsame, '(B3) %s: missingness mask identical' % fn,
            '(B3) %s: NULL LOCATIONS DIFFER' % fn)
        chk(maxdiff <= TOL, '(B4) %s: numeric values equal (max|diff| %.3g)' % (fn, maxdiff),
            '(B4) %s: numeric mismatch, max|diff| %.6g' % (fn, maxdiff))
        chk(intstr_ok, '(B5) %s: integer/string values identical' % fn,
            '(B5) %s: integer/string mismatch' % fn)
        bi = sha1(gp) == sha1(rp)
        if bi:
            byte_identical += 1
        chk(bi, '(B6) %s: byte-identical to golden' % fn,
            '(B6) %s: NOT byte-identical' % fn)
        nf = len([c for c in g.columns if c not in audit_cols(H) + [TARGET]])
        chk(nf == EXP_FEAT[h][p], '(B7) %s: %d model features' % (fn, nf),
            '(B7) %s: %d model features, expected %d' % (fn, nf, EXP_FEAT[h][p]))
        maxdiff_report[fn] = maxdiff
        print('%-22s %-7s %-8s %-7s %-10.3g %-8s %-7s %d/%d'
              % (fn, 'same' if same_schema else 'DIFF', 'same' if same_rows else 'DIFF',
                 'same' if nullsame else 'DIFF', maxdiff, 'exact' if intstr_ok else 'DIFF',
                 'yes' if bi else 'NO', len(r), nf))
print()
print('byte-identical files: %d / 16' % byte_identical)
print('worst max|diff| across all 16 files: %.3g' % max(maxdiff_report.values()))

for h, H in HOR:
    ids, cls = [], []
    for p in POS:
        d = pd.read_csv(os.path.join(RECON, '%s_%s_RAW.csv' % (p, h)), encoding='utf-8-sig')
        ids += list(d['wyscout_id'])
        cls += list(d[TARGET])
    chk(len(ids) == 2101 and len(set(ids)) == 2101,
        '(B8) %s: positional partition exact (2,101 players once each)' % h,
        '(B8) %s: partition broken (%d rows, %d unique)' % (h, len(ids), len(set(ids))))
    vc = pd.Series(cls).value_counts().to_dict()
    chk({k: int(vc.get(k, 0)) for k in EXP_CLASS} == EXP_CLASS,
        '(B9) %s: class counts 74/374/1653' % h, '(B9) %s: class counts %s' % (h, vc))

# ======================================================================================
# (C) independent per-family recomputation, from the position-specific PRE
# ======================================================================================
print()
print('=' * 112)
print('(C) INDEPENDENT FAMILY CHECKS  -  recomputed from PRE by a separate code path')
print('=' * 112)
q = pd.read_csv(os.path.join(BASE, 'research', 'career_population_scope_audit',
                             'data', 'verify_q1_player_level.csv'), encoding='utf-8-sig')
q = q.rename(columns={q.columns[0]: 'wyscout_id'})
qpos = dict(zip(q['wyscout_id'], q['position']))


def rs_groups(pre, wid):
    d = pre[pre['wyscout_id'] == wid].sort_values(['research_season_index', 'pre_row_ordinal'])
    return [(rs, g) for rs, g in d.groupby('research_season_index', sort=True)]


def iv_per90(pre, wid, metric):
    rs_v, rs_w = [], []
    for rs, g in rs_groups(pre, wid):
        v, mn = g[metric].values, g['minutes_played'].values
        num = sum(vv * mm for vv, mm in zip(v, mn) if np.isfinite(vv))
        den = sum(mm for vv, mm in zip(v, mn) if np.isfinite(vv))
        rs_v.append(num / den if den > 0 else np.nan)
        rs_w.append(float(np.nansum(mn)))
    num = sum(v * w for v, w in zip(rs_v, rs_w) if np.isfinite(v))
    den = sum(w for v, w in zip(rs_v, rs_w) if np.isfinite(v))
    return num / den if den > 0 else np.nan


#  frozen partner map, written out independently of the converter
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


def iv_pct(pre, wid, metric):
    part = PCT_PARTNER[metric]
    NUM = DEN = 0.0
    seen = False
    for rs, g in rs_groups(pre, wid):
        for vv, ss, mm in zip(g[metric].values, g[part].values,
                              g['minutes_played'].values):
            dd = ss * mm / 90.0
            if np.isfinite(vv) and np.isfinite(dd):
                NUM += vv / 100.0 * dd
                DEN += dd
                seen = True
    return 100.0 * NUM / DEN if (seen and DEN > 0) else np.nan


def iv_avg_longpass(pre, wid):
    m = 'Average long pass length, m'
    rs_v, rs_w = [], []
    for rs, g in rs_groups(pre, wid):
        v = g[m].values
        w90 = g['Long passes per 90'].values
        mn = g['minutes_played'].values
        w = [ww * mm / 90.0 for ww, mm in zip(w90, mn)]
        num = sum(vv * ww for vv, ww in zip(v, w) if np.isfinite(vv) and np.isfinite(ww))
        den = sum(ww for vv, ww in zip(v, w) if np.isfinite(vv) and np.isfinite(ww))
        rs_v.append(num / den if den > 0 else np.nan)
        n2 = sum(ww * mm for ww, mm in zip(w90, mn) if np.isfinite(ww))
        d2 = sum(mm for ww, mm in zip(w90, mn) if np.isfinite(ww))
        cons90 = n2 / d2 if d2 > 0 else np.nan
        rs_w.append(cons90 * float(np.nansum(mn)) / 90.0)
    num = sum(v * w for v, w in zip(rs_v, rs_w) if np.isfinite(v))
    den = sum(w for v, w in zip(rs_v, rs_w) if np.isfinite(v))
    return num / den if den > 0 else np.nan


def iv_csr(pre, wid):
    """matches-weighted mean of the NORMALIZABLE stored rate (never the raw count)"""
    num = den = 0.0
    for rs, g in rs_groups(pre, wid):
        for vv, mm in zip(g['clean_sheet_rate'].values, g['matches_played'].values):
            if np.isfinite(vv) and np.isfinite(mm):
                num += vv * mm
                den += mm
    return num / den if den > 0 else np.nan


def iv_csr_from_raw(pre, wid):
    """independent cross-check of the identity branch against the raw clean-sheet count"""
    cs = mp = 0.0
    for rs, g in rs_groups(pre, wid):
        cs += float(np.nansum(g['acc_clean_sheets'].values))
        mp += float(np.nansum(g['matches_played'].values))
    return cs / mp if mp > 0 else np.nan


def iv_trend(pre, wid, metric, kind):
    seq = []
    for rs, g in rs_groups(pre, wid):
        if kind == 'pct':
            part = PCT_PARTNER[metric]
            NUM = DEN = 0.0
            for vv, ss, mm in zip(g[metric].values, g[part].values,
                                  g['minutes_played'].values):
                dd = ss * mm / 90.0
                if np.isfinite(vv) and np.isfinite(dd):
                    NUM += vv / 100.0 * dd
                    DEN += dd
            seq.append(100.0 * NUM / DEN if DEN > 0 else np.nan)
        elif kind == 'csr':
            num = den = 0.0
            for vv, mm in zip(g['clean_sheet_rate'].values, g['matches_played'].values):
                if np.isfinite(vv) and np.isfinite(mm):
                    num += vv * mm
                    den += mm
            seq.append(num / den if den > 0 else np.nan)
        else:
            v, mn = g[metric].values, g['minutes_played'].values
            num = sum(vv * mm for vv, mm in zip(v, mn) if np.isfinite(vv))
            den = sum(mm for vv, mm in zip(v, mn) if np.isfinite(vv))
            seq.append(num / den if den > 0 else np.nan)
    if len(seq) < 2 or any(not np.isfinite(x) for x in seq):
        return np.nan
    return float(seq[-1] - np.mean(seq[:-1]))


def iv_shares(pre, wid):
    tmin = tav = tmatch = t1 = 0.0
    per_rs = []
    for rs, g in rs_groups(pre, wid):
        sm = float(np.nansum(g['minutes_played'].values))
        sa = float(np.nansum(g['league_season_available_minutes'].values))
        tmin += sm
        tav += sa
        tmatch += float(np.nansum(g['matches_played'].values))
        t1 += float(np.nansum(g['minutes_played'].where(g['tier'] == 1, 0.0).values))
        per_rs.append(min(sm / sa, 1.05) if sa > 0 else np.nan)
    return dict(minutes_share=round(min(tmin / tav, 1.05), 6) if tav > 0 else np.nan,
                mpa=round(tmin / tmatch, 4) if tmatch > 0 else np.nan,
                weakest=round(float(np.nanmin(per_rs)), 6),
                tier1_share=round(t1 / tmin, 6) if tmin > 0 else np.nan,
                ms_trend=(np.nan if len(per_rs) < 2 or any(not np.isfinite(x) for x in per_rs)
                          else float(per_rs[-1] - np.mean(per_rs[:-1]))))


def iv_mv(pre, wid):
    seq = []
    for rs, g in rs_groups(pre, wid):
        row = g.sort_values('minutes_played', ascending=False).iloc[0]
        v = row['mv_end_eur']
        if pd.isna(v) or float(v) <= 0:
            v = row['mv_start_eur']
        seq.append(float(v) if pd.notna(v) and float(v) > 0 else np.nan)
    obs = [v for v in seq if np.isfinite(v)]
    last = round(float(np.log(seq[-1])), 6) if np.isfinite(seq[-1]) else np.nan
    rec = (np.nan if len(seq) < 2 or not (np.isfinite(seq[-1]) and np.isfinite(seq[-2]))
           else float(np.log(seq[-1]) - np.log(seq[-2])))
    earlier = [v for v in seq[:-1] if np.isfinite(v)]
    pk = (np.nan if (not earlier or not np.isfinite(seq[-1]))
          else float(np.log(seq[-1]) - np.log(max(earlier))))
    return dict(nobs=len(obs), last=last, recent=rec, peak=pk)


def iv_misc(pre, wid):
    gs = rs_groups(pre, wid)
    prim_last = gs[-1][1].sort_values('minutes_played', ascending=False).iloc[0]
    prim_first = gs[0][1].sort_values('minutes_played', ascending=False).iloc[0]
    inj = sum(float(g.sort_values('minutes_played', ascending=False).iloc[0]['inj_days_out'])
              for _, g in gs)
    tot = [float(np.nansum(g['minutes_played'].values)) for _, g in gs]
    best = max(range(len(gs)), key=lambda i: tot[i])
    hrow = gs[best][1].sort_values('minutes_played', ascending=False).iloc[0]
    bd = pd.to_datetime(prim_first['birthday'], errors='coerce')
    rs1 = pd.Timestamp('%d-07-01' % int(prim_first['season_start_year']))
    d = pre[pre['wyscout_id'] == wid]
    mins = d.groupby('pos_row_coarse')['minutes_played'].sum()
    return dict(inj=inj, height=float(hrow['height_cm_row']),
                age=round((rs1 - bd).days / 365.25, 6),
                ppt=float(prim_last['tm_prior_paid_transfer_count']),
                pmf=round(float(np.log1p(float(prim_last['tm_prior_max_fee_eur']))), 6),
                tier_dir=(1 if (int(prim_first['tier']) == 2 and int(prim_last['tier']) == 1)
                          else (-1 if (int(prim_first['tier']) == 1
                                       and int(prim_last['tier']) == 2) else 0)),
                pos=mins.idxmax(), pos_share=round(float(mins.max() / mins.sum()), 6),
                mismatch=int(mins.idxmax() != qpos.get(wid)))


CASES = [
    ('PER90', 'RS1_5', 'DEF', 'Passes per 90', lambda pr, w: iv_per90(pr, w, 'Passes per 90')),
    ('PAdj', 'RS1_5', 'DEF', 'PAdj Interceptions',
     lambda pr, w: iv_per90(pr, w, 'PAdj Interceptions')),
    ('PAdj (rev3)', 'RS1_5', 'MID', 'PAdj Sliding tackles',
     lambda pr, w: iv_per90(pr, w, 'PAdj Sliding tackles')),
    ('PCT reconstruction', 'RS1_5', 'DEF', 'Accurate passes, %',
     lambda pr, w: iv_pct(pr, w, 'Accurate passes, %')),
    ('PCT (rev3)', 'RS1_5', 'DEF', 'Accurate crosses, %',
     lambda pr, w: iv_pct(pr, w, 'Accurate crosses, %')),
    ('PCT (rev3)', 'RS1_5', 'GK', 'Accurate short / medium passes, %',
     lambda pr, w: iv_pct(pr, w, 'Accurate short / medium passes, %')),
    ('PCT special partner', 'RS1_5', 'GK', 'Save rate, %',
     lambda pr, w: iv_pct(pr, w, 'Save rate, %')),
    ('PCT (rev3)', 'RS1_5', 'FWD', 'Defensive duels won, %',
     lambda pr, w: iv_pct(pr, w, 'Defensive duels won, %')),
    ('event-weighted AVG', 'RS1_5', 'GK', 'Average long pass length, m',
     lambda pr, w: iv_avg_longpass(pr, w)),
    ('clean_sheet_rate (from the rate column)', 'RS1_5', 'GK', 'clean_sheet_rate', iv_csr),
    ('clean_sheet_rate (raw cross-check)', 'RS1_5', 'GK', 'clean_sheet_rate', iv_csr_from_raw),
    ('PCT partner-only metric', 'RS1_5', 'GK', 'Save rate, %',
     lambda pr, w: iv_pct(pr, w, 'Save rate, %')),
    ('professional trend', 'RS1_5', 'DEF', 'trend_xa',
     lambda pr, w: iv_trend(pr, w, 'xA per 90', 'p90')),
    ('professional trend (rev3)', 'RS1_5', 'DEF', 'trend_defensive_duels_won_pct',
     lambda pr, w: iv_trend(pr, w, 'Defensive duels won, %', 'pct')),
    ('professional trend (GK)', 'RS1_3', 'GK', 'trend_clean_sheet_rate',
     lambda pr, w: iv_trend(pr, w, 'clean_sheet_rate', 'csr')),
    ('professional trend (AVG)', 'RS1_2', 'GK', 'trend_avg_long_pass_length',
     lambda pr, w: iv_trend(pr, w, 'Average long pass length, m', 'avg')),
    ('minutes share', 'RS1_5', 'MID', 'minutes_share_horizon',
     lambda pr, w: iv_shares(pr, w)['minutes_share']),
    ('minutes per appearance', 'RS1_5', 'MID', 'minutes_per_appearance_horizon',
     lambda pr, w: iv_shares(pr, w)['mpa']),
    ('weakest season share', 'RS1_5', 'FWD', 'weakest_season_minutes_share_horizon',
     lambda pr, w: iv_shares(pr, w)['weakest']),
    ('role trend', 'RS1_5', 'FWD', 'minutes_share_trend_horizon',
     lambda pr, w: iv_shares(pr, w)['ms_trend']),
    ('Tier share', 'RS1_5', 'DEF', 'tier1_minutes_share_horizon',
     lambda pr, w: iv_shares(pr, w)['tier1_share']),
    ('MV latest', 'RS1_5', 'MID', 'mv_log_last_horizon', lambda pr, w: iv_mv(pr, w)['last']),
    ('MV observed', 'RS1_5', 'MID', 'mv_observed_horizon', lambda pr, w: iv_mv(pr, w)['nobs']),
    ('MV recent change', 'RS1_5', 'MID', 'mv_recent_change_horizon',
     lambda pr, w: iv_mv(pr, w)['recent']),
    ('MV prior peak', 'RS1_5', 'MID', 'mv_vs_prior_peak_horizon',
     lambda pr, w: iv_mv(pr, w)['peak']),
    ('transfer count', 'RS1_5', 'FWD', 'prior_paid_transfers_horizon',
     lambda pr, w: iv_misc(pr, w)['ppt']),
    ('max transfer fee', 'RS1_5', 'FWD', 'prior_max_paid_transfer_fee_log_horizon',
     lambda pr, w: iv_misc(pr, w)['pmf']),
    ('injury', 'RS1_5', 'DEF', 'inj_days_out_horizon', lambda pr, w: iv_misc(pr, w)['inj']),
    ('Tier direction', 'RS1_5', 'DEF', 'tier_direction_horizon',
     lambda pr, w: iv_misc(pr, w)['tier_dir']),
    ('age', 'RS1_5', 'GK', 'age_at_first_observed_rs', lambda pr, w: iv_misc(pr, w)['age']),
    ('height', 'RS1_5', 'GK', 'height_cm', lambda pr, w: iv_misc(pr, w)['height']),
    ('position assignment', 'RS1_5', 'DEF', 'pos_dominant_share',
     lambda pr, w: iv_misc(pr, w)['pos_share']),
    ('pos_label_mismatch', 'RS1_5', 'MID', 'pos_label_mismatch',
     lambda pr, w: iv_misc(pr, w)['mismatch']),
]
print('%-28s %-7s %-4s %-38s %6s %10s'
      % ('family', 'horizon', 'pos', 'final feature', 'n', 'max|diff|'))
for label, h, p, col, fn_ in CASES:
    g = pd.read_csv(os.path.join(GOLD, '%s_%s_RAW.csv' % (p, h)), encoding='utf-8-sig')
    pre = PRE[(h, p)]
    ids = list(g['wyscout_id'].values[:25])
    md, nbad, n = 0.0, 0, 0
    for wid in ids:
        want = fn_(pre, wid)
        got = g.loc[g['wyscout_id'] == wid, col].iloc[0]
        n += 1
        if pd.isna(want) and pd.isna(got):
            continue
        if pd.isna(want) != pd.isna(got):
            nbad += 1
            continue
        dd = abs(float(want) - float(got))
        md = max(md, dd)
        if dd > 1e-9:
            nbad += 1
    chk(nbad == 0, '(C) %s / %s / %s / %s reproduces on %d players (max|diff| %.3g)'
        % (label, h, p, col, n, md),
        '(C) %s / %s / %s / %s: %d of %d players differ' % (label, h, p, col, nbad, n))
    print('%-28s %-7s %-4s %-38s %6d %10.3g%s'
          % (label, h, p, col[:38], n, md, '' if nbad == 0 else '   <-- %d BAD' % nbad))

# ======================================================================================
# (D) completeness and necessity, per file
# ======================================================================================
print()
print('=' * 112)
print('(D) PRE COMPLETENESS AND NECESSITY, per file')
print('=' * 112)
man = pd.read_csv(os.path.join(PRE_DIR, 'AGGREGATION_MANIFEST.csv'), encoding='utf-8-sig')
chk(len(man) == 559, '(D1) AGGREGATION_MANIFEST.csv maps all 559 MODEL_FEATURE slots',
    '(D1) AGGREGATION_MANIFEST.csv has %d rows, expected 559' % len(man))
tot_unmapped = tot_unused = 0
for h, H in HOR:
    for p in POS:
        fn = '%s_%s_PRE.csv' % (h, p)
        d = PRE[(h, p)]
        gcols = pd.read_csv(os.path.join(GOLD, '%s_%s_RAW.csv' % (p, h)),
                            encoding='utf-8-sig', nrows=1).columns
        feats = [c for c in gcols if c not in audit_cols(H) + [TARGET]]
        sub = man[man['pre_file'] == fn]
        have = set(sub['final_feature'])
        unmapped = [c for c in feats if c not in have]
        tot_unmapped += len(unmapped)
        chk(not unmapped, '(D2) %s: all %d final features mapped' % (fn, len(feats)),
            '(D2) %s: unmapped %s' % (fn, unmapped[:5]))
        chk(len(sub) == len(feats),
            '(D3) %s: manifest row count equals the POOL feature count (%d)' % (fn, len(feats)),
            '(D3) %s: manifest %d rows vs %d features' % (fn, len(sub), len(feats)))
        nosrc = sub[sub['source_PRE_fields'].isna() |
                    (sub['source_PRE_fields'].astype(str).str.strip() == '')]
        chk(len(nosrc) == 0, '(D4) %s: every manifest row names its PRE source' % fn,
            '(D4) %s: %d manifest rows with no PRE source' % (fn, len(nosrc)))
        ref = ' | '.join(sub['source_PRE_fields'].astype(str).tolist())
        ssub = sch[sch['pre_file'] == fn]
        unused = []
        for _, row in ssub.iterrows():
            c = row['column']
            if c in ref or row['role'] in ('AUDIT', 'CONTEXT', 'IDENTIFIER',
                                           'TIME_INDEX', 'TARGET'):
                continue
            unused.append(c)
        tot_unused += len(unused)
        chk(not unused, '(D5) %s: no unused PRE column' % fn,
            '(D5) %s: PRE columns referenced by nothing: %s' % (fn, unused))
print('  manifest rows                                     : %d  (expected 559)' % len(man))
print('  unmapped final features across all 16 files        : %d' % tot_unmapped)
print('  unused PRE columns across all 16 files             : %d' % tot_unused)
nrm = man['normalizable_source'].map(lambda v: str(v).strip().upper() in ('TRUE', '1', 'YES'))
print('  slots whose value moves under normalization        : %d of %d'
      % (int(nrm.sum()), len(man)))
print('  PRE schema rows (file x column)                    : %d  (%d adjustable instances)'
      % (len(sch), int(sch['normalization_allowed'].sum())))

# ======================================================================================
# (E) leakage audit
# ======================================================================================
print()
print('=' * 112)
print('(E) CONTRACT AND LEAKAGE AUDIT')
print('=' * 112)
ALLOWED_META = {'pos_horizon', 'pos_career_label', 'final_class', 'acc_clean_sheets'}
BANNED = ['pctile', 'percentile', '_rank', 'award', 'tots', 'ballon', 'yashin',
          'fifpro', 'golden', 'oof_', 'tgt_', 'contract', 'sofa',
          'trend_', 'pos_dominant_share', 'pos_label_mismatch',
          'm::', 'den::', 'den90::', 'denacc::', 'avgw::', 'avgw90::']
for h, H in HOR:
    for p in POS:
        fn = '%s_%s_PRE.csv' % (h, p)
        d = PRE[(h, p)]
        cols = list(d.columns)
        ssub = sch[sch['pre_file'] == fn].set_index('column')
        bad = [c for c in cols if c not in ALLOWED_META
               and any(b in c.lower() for b in BANNED)]
        chk(not bad, '(E1) %s: no banned column and no immutable football-statistic alias' % fn,
            '(E1) %s: BANNED COLUMNS %s' % (fn, bad))
        # the simplified contract: every football statistic is normalizable, nothing else is
        mcols = [c for c in cols if c not in STRUCTURAL_COLUMNS]
        notnorm = [c for c in mcols if not bool(ssub.loc[c, 'normalization_allowed'])]
        chk(not notnorm,
            '(E2) %s: all %d football statistics are normalization-eligible' % (fn, len(mcols)),
            '(E2) %s: football statistics marked immutable: %s' % (fn, notnorm))
        nonm = [c for c in cols if c in STRUCTURAL_COLUMNS
                and bool(ssub.loc[c, 'normalization_allowed'])]
        chk(sorted(nonm) == ['mv_end_eur', 'mv_start_eur'],
            '(E3) %s: the only structural normalizable columns are the two MV observations' % fn,
            '(E3) %s: unexpected normalizable columns %s' % (fn, nonm))
        # target and audit metadata are present, frozen and non-normalizable
        chk(TARGET in cols and ssub.loc[TARGET, 'role'] == 'TARGET'
            and not bool(ssub.loc[TARGET, 'normalization_allowed']),
            '(E4) %s: final_class present as frozen non-normalizable TARGET' % fn,
            '(E4) %s: final_class role/normalizability WRONG' % fn)
        chk(d.groupby('wyscout_id')[TARGET].nunique().eq(1).all(),
            '(E5) %s: final_class constant per player' % fn,
            '(E5) %s: final_class varies within a player' % fn)
        chk(ssub.loc['pos_career_label', 'role'] == 'AUDIT'
            and not bool(ssub.loc['pos_career_label', 'normalization_allowed']),
            '(E6) %s: pos_career_label is AUDIT and non-normalizable' % fn,
            '(E6) %s: pos_career_label role/normalizability WRONG' % fn)
        chk(int(d['research_season_index'].max()) == H,
            '(E7) %s: no Research Season beyond the horizon' % fn,
            '(E7) %s: Research Season beyond the horizon' % fn)
        # class totals across the four cohorts of a horizon
vc_all = {}
for h, H in HOR:
    cnt = {}
    for p in POS:
        d = PRE[(h, p)].drop_duplicates('wyscout_id')
        for k, v in d[TARGET].value_counts().items():
            cnt[k] = cnt.get(k, 0) + int(v)
    chk(cnt == EXP_CLASS, '(E8) %s: frozen target in PRE totals 74/374/1653' % h,
        '(E8) %s: PRE target totals %s' % (h, cnt))
print('  Simplified contract verified on all 16 files:')
print('    every football statistic is normalization-eligible, with no immutable alias;')
print('    the only other normalizable columns are mv_start_eur and mv_end_eur;')
print('    final_class is present as frozen non-normalizable TARGET metadata (74/374/1653);')
print('    pos_career_label is AUDIT; no trend, horizon feature or banned field appears.')

# ---- the converter must be self-contained
print()
print('=' * 112)
print('(F) CONVERTER SELF-CONTAINMENT')
print('=' * 112)
conv = os.path.join(WS, 'scripts', 'build_pool_from_pre_agg.py')
src = io.open(conv, encoding='utf-8').read()
reads = re.findall(r'(?:pd\.read_csv|pd\.read_parquet|open)\s*\(', src)
chk(len(reads) == 1, '(F1) the converter performs exactly one file read (the PRE csv)',
    '(F1) the converter performs %d file reads' % len(reads))
for bad_dep in ['Combined Data', 'verify_q1', 'career_population', 'league_tiers',
                'pre_model_raw', 'awards_and_extra', 'PRE_MODEL_RESEARCH_DESIGN']:
    chk(bad_dep not in src.replace('It does not read Combined Data, awards data, any label or '
                                   'population artefact, any tier or', ''),
        '(F2) the converter contains no reference to %s' % bad_dep,
        '(F2) the converter still references %s' % bad_dep)
print('  file reads in build_pool_from_pre_agg.py : %d  (expected 1: the PRE csv)' % len(reads))
print('  no reference to Combined Data, label artefacts, tier files, the spec or golden pools.')

# ======================================================================================
print()
print('=' * 112)
print('PRE-AGG ROUND-TRIP VERIFICATION  (16 position x horizon PRE files)')
print('=' * 112)
print('PASSED : %d checks' % len(ok))
print('FAILED : %d checks' % len(fail))
if fail:
    print()
    print('-' * 112)
    print('FAILURES')
    print('-' * 112)
    for f in fail:
        print('  FAIL  %s' % f)
    sys.exit(1)
print()
print('  *** ALL %d CHECKS PASS - 0 FAILURES ***' % len(ok))
print('  byte-identical golden reconstructions: %d / 16' % byte_identical)
print('  worst numeric deviation across all 16 files: %.3g' % max(maxdiff_report.values()))
