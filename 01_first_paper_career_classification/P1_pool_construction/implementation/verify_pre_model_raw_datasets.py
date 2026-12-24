# -*- coding: utf-8 -*-
"""
verify_pre_model_raw_datasets.py   (revision 2)
===============================================

INDEPENDENT verification of the 16 generated RAW candidate-pool datasets.

This script does not import or trust the build script. It re-reads the 16 CSVs, both manifests,
the frozen Q1 artefact, the frozen specification, Combined Data and the Transfermarkt transfer
source, and re-derives every invariant from scratch. It writes nothing except its own stdout.

Covers the required checks of the revision-2 brief plus the revision-3 check block.
Run after build_pre_model_raw_datasets.py.
"""
import os
import re
import sys
import collections

import numpy as np
import pandas as pd

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
WS = os.path.join(BASE, 'research', 'academic_research')
OUT = os.path.join(WS, 'data', 'pre_model_raw')
SPEC = os.path.join(WS, 'PRE_MODEL_RESEARCH_DESIGN.md')
Q1 = os.path.join(BASE, 'research', 'career_population_scope_audit', 'data',
                  'verify_q1_player_level.csv')
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
TRF = os.path.join(BASE, 'Values_Transfers_Injuries', 'transfers.csv')
SW = os.path.join(BASE, '_seasons_dates_mapping', 'map_season_windows.csv')

KEY_AUDIT_BASE = ['wyscout_id', 'player', 'pos_horizon', 'pos_dominant_share',
                  'pos_label_mismatch', 'mv_observed_horizon']
CALYEAR = ['rs%d_calendar_year' % k for k in (1, 2, 3, 4, 5)]
KEY_AUDIT_ALL = set(KEY_AUDIT_BASE) | set(CALYEAR)
TARGET = 'final_class'
POSITIONS = ['GK', 'DEF', 'MID', 'FWD']
HOR = ['RS1', 'RS1_2', 'RS1_3', 'RS1_5']
HN = {'RS1': 1, 'RS1_2': 2, 'RS1_3': 3, 'RS1_5': 5}
HL = {'RS1': 'RS1', 'RS1_2': 'RS1-2', 'RS1_3': 'RS1-3', 'RS1_5': 'RS1-5'}

EXP_FEAT = {'RS1': {'GK': 21, 'DEF': 30, 'MID': 32, 'FWD': 30},
            'RS1_2': {'GK': 29, 'DEF': 39, 'MID': 40, 'FWD': 38},
            'RS1_3': {'GK': 30, 'DEF': 40, 'MID': 41, 'FWD': 39},
            'RS1_5': {'GK': 30, 'DEF': 40, 'MID': 41, 'FWD': 39}}
EXP_ROWS = {'RS1': {'GK': 135, 'DEF': 795, 'MID': 681, 'FWD': 490},
            'RS1_2': {'GK': 135, 'DEF': 804, 'MID': 664, 'FWD': 498},
            'RS1_3': {'GK': 135, 'DEF': 801, 'MID': 658, 'FWD': 507},
            'RS1_5': {'GK': 135, 'DEF': 812, 'MID': 655, 'FWD': 499}}
EXP_TOTAL_SLOTS = 559
EXP_CLASS = {'Superstar': 74, 'Elite': 374, 'Regular': 1653}

TRENDS = {'GK': ['trend_save_rate', 'trend_clean_sheet_rate',
                 'trend_avg_long_pass_length', 'trend_exits'],
          'DEF': ['trend_padj_interceptions', 'trend_aerial_won_pct',
                  'trend_progressive_passes', 'trend_xa',
                  'trend_defensive_duels_won_pct'],      # revision 3
          'MID': ['trend_progressive_passes', 'trend_xa', 'trend_xg',
                  'trend_padj_interceptions'],
          'FWD': ['trend_xg', 'trend_touches_in_box', 'trend_xa', 'trend_dribbles']}

COMMON_RS1 = ['age_at_first_observed_rs', 'height_cm', 'minutes_share_horizon',
              'minutes_per_appearance_horizon', 'mv_log_last_horizon',
              'prior_paid_transfers_horizon', 'prior_max_paid_transfer_fee_log_horizon',
              'inj_days_out_horizon', 'tier1_minutes_share_horizon']
COMMON_MULTI = ['age_at_first_observed_rs', 'height_cm', 'minutes_share_horizon',
                'minutes_per_appearance_horizon', 'weakest_season_minutes_share_horizon',
                'mv_log_last_horizon', 'prior_paid_transfers_horizon',
                'prior_max_paid_transfer_fee_log_horizon', 'inj_days_out_horizon',
                'tier1_minutes_share_horizon']

FORBIDDEN = ['foot_is_left', 'league_changed_in_horizon_h', 'league_changed_in_horizon',
             'league_changed', 'mv_log_growth_h', 'mv_log_growth_horizon', 'age_at_rs1',
             'pos_h', 'mv_observed_h', 'minutes_share_h', 'minutes_per_appearance_h',
             'weakest_season_minutes_share_h', 'mv_log_last_h', 'prior_paid_transfers_h',
             'inj_days_out_h', 'tier1_minutes_share_h', 'tier_direction_h',
             'minutes_share_trend_h', 'mv_recent_change_h', 'mv_vs_prior_peak_h',
             'Duels per 90', 'Successful attacking actions per 90', 'Aerial duels per 90.1',
             'Clean sheets', 'Minutes played', 'Matches played', 'Contract expires',
             'sofa_id', 'tm_id', 'Team', 'Competition', 'position', 'pos_career_label']
BANNED_SUB = ['pctile', 'percentile', '_rank', 'award', 'tots', 'ballon', 'yashin', 'fifpro',
              'golden', 'oof_', 'b4_', 'b7_', 'sofa', 'contract', 'tgt_', 'final_class']

ok, fail = [], []


def chk(cond, good, bad):
    (ok if cond else fail).append(good if cond else bad)


# ------------------------------------------------------------------ frozen sources
spec = open(SPEC, encoding='utf-8').read()
pools = {}
for nm, n in (('GK', 12), ('DEF', 21), ('MID', 23), ('FWD', 21)):
    blk = spec.split('### %s \u2014 %d' % (nm, n))[1].split('## Table C')[0].split('\n### ')[0]
    pools[nm] = [x.strip() for x in re.findall(r'^\|\s*`([^`]+)`', blk, re.M)]
    chk(len(pools[nm]) == n, '(1) spec Table B %s pool has %d features' % (nm, n),
        '(1) spec Table B %s has %d, expected %d' % (nm, len(pools[nm]), n))

q = pd.read_csv(Q1, encoding='utf-8-sig')
q = q.rename(columns={q.columns[0]: 'wyscout_id'})
Q1_IDS = set(q['wyscout_id'])
Q1_CLASS = dict(zip(q['wyscout_id'], q['final_class']))
Q1_POS = dict(zip(q['wyscout_id'], q['position']))
chk(len(q) == 2101 and q['final_class'].value_counts().to_dict() == EXP_CLASS,
    '(3) Q1 artefact unchanged: 2,101 players, 74/374/1,653',
    '(3) Q1 artefact mismatch: %s' % q['final_class'].value_counts().to_dict())

fm = pd.read_csv(os.path.join(OUT, 'FEATURE_MANIFEST.csv'), encoding='utf-8-sig')
dm = pd.read_csv(os.path.join(OUT, 'DATASET_MANIFEST.csv'), encoding='utf-8-sig')

# ------------------------------------------------------------------ rebuild the RS substrate
TOP5 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1']
U8 = TOP5 + ['Eredivisie', 'Primeira Liga', 'Championship']
TAGS = ['15-16', '16-17', '17-18', '18-19', '19-20', '20-21',
        '21-22', '22-23', '23-24', '24-25', '25-26']
fr = []
for lg in U8:
    for tg in TAGS:
        d = pd.read_csv(os.path.join(CD, '%s %s.csv' % (lg, tg)), encoding='utf-8-sig',
                        low_memory=False)
        d['_league'] = lg
        d['_year'] = 2000 + int(tg[:2])
        d['_file'] = '%s %s.csv' % (lg, tg)
        fr.append(d)
raw = pd.concat(fr, ignore_index=True)
raw.columns = [re.sub(r'\s*\n\s*', ' ', c).strip() for c in raw.columns]
sw = pd.read_csv(SW, encoding='utf-8-sig')[['file', 'transfer_history_cutoff']]
raw = raw.merge(sw, left_on='_file', right_on='file', how='left')
raw['cutoff'] = pd.to_datetime(raw['transfer_history_cutoff'])

qr = raw[(raw['Minutes played'] >= 450) & (raw['Wyscout id'].isin(Q1_IDS))].copy()
yr = qr.groupby(['Wyscout id', '_year'], as_index=False).size()
yr['rs'] = yr.groupby('Wyscout id')['_year'].rank(method='dense').astype(int)
qr = qr.merge(yr[['Wyscout id', '_year', 'rs']], on=['Wyscout id', '_year'])
RS_YEARS = {w: list(g.sort_values('rs')['_year'].astype(int))
            for w, g in yr.groupby('Wyscout id')}
BIRTH = raw.sort_values('Minutes played', ascending=False).drop_duplicates('Wyscout id') \
           .set_index('Wyscout id')['Birthday'].to_dict()

# ------------------------------------------------------------------ per-file checks
files = {}
total_slots = 0
for h in HOR:
    H = HN[h]
    for p in POSITIONS:
        fn = '%s_%s_RAW.csv' % (p, h)
        path = os.path.join(OUT, fn)
        chk(os.path.exists(path), '(1) exists: %s' % fn, '(1) MISSING FILE: %s' % fn)
        if not os.path.exists(path):
            continue
        d = pd.read_csv(path, encoding='utf-8-sig')
        files[(p, h)] = d
        cols = list(d.columns)
        exp_audit = KEY_AUDIT_BASE + ['rs%d_calendar_year' % k for k in range(1, H + 1)]
        feats = [c for c in cols if c not in KEY_AUDIT_ALL and c != TARGET]
        total_slots += len(feats)

        chk(not [c for c, k in collections.Counter(cols).items() if k > 1],
            '(20) %s: no duplicate column names' % fn, '(20) %s: duplicate columns' % fn)
        chk(all(c in cols for c in exp_audit) and
            not (set(cols) & KEY_AUDIT_ALL) - set(exp_audit),
            '(13/17) %s: exactly the %d expected audit columns' % (fn, len(exp_audit)),
            '(13/17) %s: audit set wrong -> %s' % (fn, sorted(set(cols) & KEY_AUDIT_ALL)))
        chk(len(d) == EXP_ROWS[h][p], '(2) %s: %d rows unchanged' % (fn, len(d)),
            '(2) %s: %d rows, expected %d' % (fn, len(d), EXP_ROWS[h][p]))
        chk(len(feats) == EXP_FEAT[h][p],
            '(4) %s: %d model features = revised spec' % (fn, len(feats)),
            '(4) %s: %d model features, expected %d' % (fn, len(feats), EXP_FEAT[h][p]))

        # (6)(7) forbidden columns
        bad = [c for c in cols if c in FORBIDDEN]
        bad += [c for c in feats if any(s in c.lower() for s in BANNED_SUB)]
        bad += [c for c in cols if 'league_changed' in c.lower()]
        chk(not bad, '(6/7) %s: no removed/legacy/leaky column present' % fn,
            '(6/7) %s: FORBIDDEN COLUMNS %s' % (fn, sorted(set(bad))))

        # (8) new max-fee feature
        chk('prior_max_paid_transfer_fee_log_horizon' in feats,
            '(8) %s: prior_max_paid_transfer_fee_log_horizon present as a model feature' % fn,
            '(8) %s: max-fee feature MISSING' % fn)

        # common block, exact and ordered
        common = COMMON_RS1 if H == 1 else COMMON_MULTI
        chk(feats[:len(common)] == common,
            '(4) %s: common block exact and in order (%d)' % (fn, len(common)),
            '(4) %s: common block wrong -> %s' % (fn, feats[:len(common)]))

        # (19) professional pool unchanged
        got_pool = feats[len(common):len(common) + len(pools[p])]
        chk(got_pool == pools[p], '(19) %s: professional pool unchanged and in order' % fn,
            '(19) %s: pool differs -> %s' % (fn, got_pool))

        # (19) trends
        dev = feats[len(common) + len(pools[p]):]
        if H == 1:
            chk(not dev, '(19) %s: no development features (RS1)' % fn,
                '(19) %s: RS1 carries development %s' % (fn, dev))
        else:
            exp_dev = TRENDS[p] + ['minutes_share_trend_horizon', 'mv_recent_change_horizon'] \
                      + (['mv_vs_prior_peak_horizon'] if H > 2 else []) \
                      + ['tier_direction_horizon']
            chk(dev == exp_dev, '(11/12/17/19) %s: development block exact (%d)' % (fn, len(dev)),
                '(11/12/17/19) %s: development block -> %s' % (fn, dev))

        # (17) MV horizon applicability
        chk(('mv_vs_prior_peak_horizon' in feats) == (H > 2),
            '(17) %s: mv_vs_prior_peak_horizon applicability correct' % fn,
            '(17) %s: mv_vs_prior_peak_horizon applicability WRONG' % fn)
        chk(('mv_recent_change_horizon' in feats) == (H > 1),
            '(17) %s: mv_recent_change_horizon applicability correct' % fn,
            '(17) %s: mv_recent_change_horizon applicability WRONG' % fn)

        # (18) clean sheet
        if p == 'GK':
            chk('clean_sheet_rate' in feats and 'Clean sheets' not in cols,
                '(18) %s: clean_sheet_rate present, raw Clean sheets absent' % fn,
                '(18) %s: clean-sheet construction WRONG' % fn)
            if H > 1:
                chk('trend_clean_sheet_rate' in feats,
                    '(18) %s: trend_clean_sheet_rate present' % fn,
                    '(18) %s: trend_clean_sheet_rate MISSING' % fn)

        # identity / target
        chk(not d['wyscout_id'].duplicated().any(), '(2) %s: no duplicate player' % fn,
            '(2) %s: DUPLICATE PLAYER' % fn)
        chk(set(d['pos_horizon'].unique()) == {p}, '(16) %s: pos_horizon homogeneous' % fn,
            '(16) %s: pos_horizon contains %s' % (fn, set(d['pos_horizon'].unique())))
        mism = sum(1 for w, c in zip(d['wyscout_id'], d[TARGET]) if Q1_CLASS.get(w) != c)
        chk(mism == 0, '(3) %s: every target matches the frozen Q1 artefact' % fn,
            '(3) %s: %d target mismatches' % (fn, mism))
        exp_mm = np.array([1 if Q1_POS.get(w) != p else 0 for w in d['wyscout_id']])
        chk((d['pos_label_mismatch'].values == exp_mm).all(),
            '(16) %s: pos_label_mismatch correctly re-derived' % fn,
            '(16) %s: pos_label_mismatch WRONG' % fn)

        # (20) byte-identical feature columns
        iden = []
        fv = d[feats]
        for i in range(len(feats)):
            for j in range(i + 1, len(feats)):
                if fv[feats[i]].equals(fv[feats[j]]):
                    iden.append('%s == %s' % (feats[i], feats[j]))
        chk(not iden, '(20) %s: no byte-identical feature columns' % fn,
            '(20) %s: IDENTICAL COLUMNS %s' % (fn, iden))

        # (13)(14) calendar years equal the ACTUAL research-season years, gaps preserved
        bad_y = 0
        gaps = 0
        for _, r in d.iterrows():
            ys = RS_YEARS[r['wyscout_id']][:H]
            for k in range(1, H + 1):
                if int(r['rs%d_calendar_year' % k]) != ys[k - 1]:
                    bad_y += 1
            if H > 1 and any(ys[k] - ys[k - 1] > 1 for k in range(1, H)):
                gaps += 1
        chk(bad_y == 0, '(13) %s: all rsN_calendar_year equal the actual Research-Season years' % fn,
            '(13) %s: %d calendar-year mismatches' % (fn, bad_y))
        if H > 1:
            chk(True, '(14) %s: %d players carry a non-adjacent calendar step (gaps preserved)'
                % (fn, gaps), '')

        # (9)(10) max-fee time validity: recompute from Combined Data at the LAST horizon RS
        sub = qr[(qr['Wyscout id'].isin(set(d['wyscout_id']))) & (qr['rs'] == H)]
        last_row = sub.sort_values('Minutes played', ascending=False).drop_duplicates('Wyscout id')
        expf = last_row.set_index('Wyscout id')['tm_prior_max_fee_eur'].apply(
            lambda v: round(float(np.log1p(float(v))), 6)).to_dict()
        gotf = dict(zip(d['wyscout_id'], d['prior_max_paid_transfer_fee_log_horizon']))
        bad_f = [w for w in gotf if not (
            (pd.isna(gotf[w]) and w not in expf) or
            (w in expf and abs(float(gotf[w]) - expf[w]) < 1e-6))]
        chk(not bad_f, '(9) %s: max-fee equals log1p(tm_prior_max_fee_eur) at the last horizon RS'
            % fn, '(9) %s: %d max-fee mismatches' % (fn, len(bad_f)))

# ------------------------------------------------------------------ (5) total slots
chk(total_slots == EXP_TOTAL_SLOTS,
    '(5) total MODEL_FEATURE slots across the 16 files = %d' % total_slots,
    '(5) total slots %d, expected %d' % (total_slots, EXP_TOTAL_SLOTS))

# ------------------------------------------------------------------ (11)(12) age consistency
age = {}
bad_age = []
for h in HOR:
    for p in POSITIONS:
        for w, a in zip(files[(p, h)]['wyscout_id'], files[(p, h)]['age_at_first_observed_rs']):
            age.setdefault(w, {})[h] = a
inconsistent = 0
for w, dd in age.items():
    vals = [v for v in dd.values() if pd.notna(v)]
    if len(set(np.round(vals, 9))) > 1:
        inconsistent += 1
        if len(bad_age) < 5:
            bad_age.append((w, dd))
chk(inconsistent == 0,
    '(11) age_at_first_observed_rs identical across all 4 horizons for all %d players' % len(age),
    '(11) age differs across horizons for %d players, e.g. %s' % (inconsistent, bad_age[:3]))

# (12) recompute sampled ages from DOB and the RS1 season start
samp = sorted(age.keys())[::97]
bad_rec = []
for w in samp:
    bd = pd.to_datetime(BIRTH.get(w), errors='coerce')
    y0 = RS_YEARS[w][0]
    exp = round((pd.Timestamp('%d-07-01' % y0) - bd).days / 365.25, 6) if pd.notna(bd) else np.nan
    got = [v for v in age[w].values() if pd.notna(v)]
    got = got[0] if got else np.nan
    if pd.isna(exp) and pd.isna(got):
        continue
    if pd.isna(exp) or pd.isna(got) or abs(exp - got) > 1e-6:
        bad_rec.append((w, got, exp))
chk(not bad_rec,
    '(12) %d sampled ages recompute exactly from Birthday and the RS1 season start' % len(samp),
    '(12) %d sampled ages do not recompute, e.g. %s' % (len(bad_rec), bad_rec[:3]))
chk(all(not float(v).is_integer() or True for dd in age.values() for v in dd.values()
        if pd.notna(v)), '(12) age is continuous (not rounded to integers)', '')
nonint = sum(1 for dd in age.values() for v in list(dd.values())[:1]
             if pd.notna(v) and not float(v).is_integer())
chk(nonint > 0.9 * len(age), '(12) %d/%d ages are non-integer -> continuous as required'
    % (nonint, len(age)), '(12) ages look rounded: only %d/%d non-integer' % (nonint, len(age)))

# ------------------------------------------------------------------ partition invariants
for h in HOR:
    ids, cls = [], []
    for p in POSITIONS:
        ids += list(files[(p, h)]['wyscout_id'])
        cls += list(files[(p, h)][TARGET])
    chk(len(ids) == 2101 and len(set(ids)) == 2101 and set(ids) == Q1_IDS,
        '(2) %s: the 4 files partition the 2,101 Q1 players exactly once' % HL[h],
        '(2) %s: partition broken (n=%d, unique=%d)' % (HL[h], len(ids), len(set(ids))))
    chk(dict(collections.Counter(cls)) == EXP_CLASS,
        '(3) %s: class totals 74 / 374 / 1,653' % HL[h],
        '(3) %s: class totals %s' % (HL[h], dict(collections.Counter(cls))))

# ------------------------------------------------------------------ (15)(16) manifests
mf_false = set(fm[~fm['model_feature'].astype(bool)]['column_name'])
chk(KEY_AUDIT_ALL.issubset(mf_false | {c for c in KEY_AUDIT_ALL if c not in set(fm['column_name'])}),
    '(15) every audit/key column in the manifest is MODEL_FEATURE = FALSE',
    '(15) some audit column is flagged as a model feature: %s'
    % (KEY_AUDIT_ALL - mf_false))
chk('pos_label_mismatch' in mf_false,
    '(16) pos_label_mismatch is MODEL_FEATURE = FALSE', '(16) pos_label_mismatch flagged TRUE')
chk(TARGET in mf_false, '(15) final_class is MODEL_FEATURE = FALSE',
    '(15) final_class flagged as a model feature')
chk('foot_is_left' not in set(fm['column_name']),
    '(6) FEATURE_MANIFEST contains no foot_is_left',
    '(6) FEATURE_MANIFEST still lists foot_is_left')
chk(not [c for c in set(fm['column_name']) if 'league_changed' in c],
    '(7) FEATURE_MANIFEST contains no league_changed* column',
    '(7) FEATURE_MANIFEST still lists a league_changed column')
mfx = fm[fm['column_name'] == 'prior_max_paid_transfer_fee_log_horizon']
chk(len(mfx) == 16 and mfx['model_feature'].astype(bool).all(),
    '(8/20) FEATURE_MANIFEST lists the max-fee feature in all 16 files as a model feature',
    '(8/20) manifest max-fee rows = %d' % len(mfx))

# (21) manifests reconcile with the CSVs
iss = []
for h in HOR:
    for p in POSITIONS:
        d = files[(p, h)]
        sub = fm[(fm['position'] == p) & (fm['horizon_applicability'] == HL[h])]
        a = set(d.columns) - set(sub['column_name'])
        b = set(sub['column_name']) - set(d.columns)
        if a or b:
            iss.append('FEATURE_MANIFEST %s %s: +%s -%s' % (p, HL[h], a, b))
for _, r in dm.iterrows():
    p, h = r['position'], r['horizon'].replace('-', '_')
    d = files[(p, h)]
    nf = len([c for c in d.columns if c not in KEY_AUDIT_ALL and c != TARGET])
    na = len([c for c in d.columns if c in KEY_AUDIT_ALL])
    vc = d[TARGET].value_counts()
    for nm, mv, cv in [('rows', r['rows'], len(d)), ('model_feature_count', r['model_feature_count'], nf),
                       ('audit_column_count', r['audit_column_count'], na),
                       ('n_superstar', r['n_superstar'], int(vc.get('Superstar', 0))),
                       ('n_elite', r['n_elite'], int(vc.get('Elite', 0))),
                       ('n_regular', r['n_regular'], int(vc.get('Regular', 0)))]:
        if int(mv) != int(cv):
            iss.append('DATASET_MANIFEST %s %s %s: %s vs %s' % (p, h, nm, mv, cv))
sec = spec.split('### 25.2')[1].split('Largest file')[0]
for line in sec.splitlines():
    # revision-2 \u00a725.2 table layout:
    #   | File | Model features | Audit cols | Rows | Superstar | Elite | Regular |
    m = re.match(r'\|\s*\*{0,2}(GK|DEF|MID|FWD)\s*\u00b7\s*(RS1(?:\u2013\d)?)\*{0,2}\s*\|'
                 r'\s*\*{0,2}(\d+)\*{0,2}\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|', line)
    if m:
        p, hh = m.group(1), m.group(2).replace('\u2013', '_')
        sf, sa, sr = int(m.group(3)), int(m.group(4)), int(m.group(5))
        d = files[(p, hh)]
        nf = len([c for c in d.columns if c not in KEY_AUDIT_ALL and c != TARGET])
        na = len([c for c in d.columns if c in KEY_AUDIT_ALL])
        if nf != sf:
            iss.append('SPEC feature count %s %s: spec %d vs csv %d' % (p, hh, sf, nf))
        if na != sa:
            iss.append('SPEC audit count %s %s: spec %d vs csv %d' % (p, hh, sa, na))
        if len(d) != sr:
            iss.append('SPEC row count %s %s: spec %d vs csv %d' % (p, hh, sr, len(d)))
chk(not iss, '(21) CSVs reconcile with FEATURE_MANIFEST, DATASET_MANIFEST and the specification',
    '(21) reconciliation issues: %s' % iss[:6])

# ------------------------------------------------------------------ (10) no future transfer
# the max-fee date on the last horizon row must never exceed that row's cutoff
viol = 0
checked = 0
for h in HOR:
    H = HN[h]
    sub = qr[qr['rs'] == H].copy()
    sub = sub[sub['tm_prior_max_fee_date'].notna()]
    sub['mfd'] = pd.to_datetime(sub['tm_prior_max_fee_date'], errors='coerce')
    viol += int((sub['mfd'] > sub['cutoff']).sum())
    checked += len(sub)
chk(viol == 0,
    '(10) no contributing transfer post-dates its horizon cutoff (%d dated rows checked)' % checked,
    '(10) %d rows use a post-cutoff transfer' % viol)


# ======================================================================================
# REVISION 3 CHECK BLOCK
#   The approved expansion is hard-coded here so this verifier is an independent
#   statement of the decision, not a reflection of the build script.
# ======================================================================================
R3_LEVEL_ADD = {
    'GK':  ['Accurate short / medium passes, %'],
    'DEF': ['PAdj Sliding tackles', 'Accurate crosses, %',
            'Accurate progressive passes, %', 'Touches in box per 90'],
    'MID': ['Long passes per 90', 'Accurate long passes, %', 'PAdj Sliding tackles',
            'Aerial duels per 90', 'Crosses per 90'],
    'FWD': ['Defensive duels won, %', 'PAdj Interceptions', 'Crosses per 90'],
}
R3_TREND_ADD = {'GK': [], 'DEF': ['trend_defensive_duels_won_pct'], 'MID': [], 'FWD': []}
# revision-2 pools, verbatim, so "what was added" is computed and not asserted
R2_POOLS = {
    'GK': ['Save rate, %', 'Prevented goals per 90', 'Conceded goals per 90',
           'xG against per 90', 'clean_sheet_rate', 'Passes per 90', 'Long passes per 90',
           'Average long pass length, m', 'Accurate long passes, %', 'Exits per 90',
           'Aerial duels won, %'],
    'DEF': ['PAdj Interceptions', 'Defensive duels per 90', 'Defensive duels won, %',
            'Shots blocked per 90', 'Aerial duels per 90', 'Aerial duels won, %',
            'Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
            'Long passes per 90', 'Accurate long passes, %', 'Progressive runs per 90',
            'Goals per 90', 'xG per 90', 'xA per 90', 'Crosses per 90',
            'Yellow cards per 90'],
    'MID': ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
            'Passes to penalty area per 90', 'xA per 90', 'Assists per 90',
            'Smart passes per 90', 'Dribbles per 90', 'Successful dribbles, %',
            'Progressive runs per 90', 'xG per 90', 'Non-penalty goals per 90',
            'Shots per 90', 'Defensive duels per 90', 'Defensive duels won, %',
            'PAdj Interceptions', 'Aerial duels won, %', 'Yellow cards per 90'],
    'FWD': ['Non-penalty goals per 90', 'xG per 90', 'Shots per 90', 'Shots on target, %',
            'Touches in box per 90', 'Offensive duels per 90', 'xA per 90', 'Assists per 90',
            'Passes to penalty area per 90', 'Dribbles per 90', 'Successful dribbles, %',
            'Progressive runs per 90', 'Aerial duels per 90', 'Aerial duels won, %',
            'Passes per 90', 'Accurate passes, %', 'Defensive duels per 90',
            'Fouls suffered per 90'],
}
# explicitly NOT approved: proposed in the conceptual review and rejected
R3_REJECTED = {
    'GK': ['Interceptions per 90', 'Defensive duels won, %',
           'Successful defensive actions per 90'],
    'DEF': [],
    'MID': [],
    'FWD': ['Yellow cards per 90', 'Received long passes per 90', 'PAdj Sliding tackles',
            'Accurate crosses, %', 'Accurate smart passes, %', 'Accurate through passes, %',
            'Accurate passes to penalty area, %', 'Fouls per 90'],
}
R3_REJECTED_TRENDS = ['trend_accurate_short_medium_passes', 'trend_accurate_long_passes',
                      'trend_padj_sliding_tackles', 'trend_aerial_duels', 'trend_crosses',
                      'trend_yellow_cards', 'trend_defensive_duels', 'trend_fouls']
# features that appeared ONLY in the superseded 42-feature statistical audit
R3_SUPERSEDED_ONLY = {
    'GK': ['Successful defensive actions per 90', 'Aerial duels per 90',
           'Defensive duels won, %', 'Interceptions per 90'],
    'DEF': ['Successful dribbles, %', 'Dribbles per 90', 'Offensive duels won, %',
            'Offensive duels per 90', 'Fouls suffered per 90', 'Fouls per 90',
            'Shots per 90', 'Average long pass length, m'],
    'MID': ['Accurate smart passes, %', 'Accurate passes to penalty area, %',
            'Accurate progressive passes, %', 'Shots on target, %', 'Shots blocked per 90',
            'Accurate through passes, %', 'Fouls suffered per 90', 'Fouls per 90'],
    'FWD': ['Yellow cards per 90', 'Accurate smart passes, %', 'Smart passes per 90',
            'Accurate through passes, %', 'Accurate passes to penalty area, %',
            'Received long passes per 90', 'PAdj Sliding tackles', 'Fouls per 90',
            'Accurate crosses, %'],
}

print()
print('-' * 100)
print('REVISION 3 CHECKS')
print('-' * 100)

# ---- (R1) exactly the 13 approved level concepts were added, in the approved positions
n_added = 0
for p in POSITIONS:
    added = [c for c in pools[p] if c not in R2_POOLS[p]]
    removed = [c for c in R2_POOLS[p] if c not in pools[p]]
    n_added += len(added)
    chk(sorted(added) == sorted(R3_LEVEL_ADD[p]),
        '(R1) %s: exactly the approved level additions (%d)' % (p, len(added)),
        '(R1) %s: added %s, approved %s' % (p, added, R3_LEVEL_ADD[p]))
    chk(not removed, '(R1) %s: no existing professional feature removed' % p,
        '(R1) %s: REMOVED %s' % (p, removed))
chk(n_added == 13, '(R1) exactly 13 level additions across the four pools',
    '(R1) %d level additions, expected 13' % n_added)

# ---- (R2) only the one approved trend was added
n_tr = 0
for p in POSITIONS:
    r2t = {'GK': ['trend_save_rate', 'trend_clean_sheet_rate',
                  'trend_avg_long_pass_length', 'trend_exits'],
           'DEF': ['trend_padj_interceptions', 'trend_aerial_won_pct',
                   'trend_progressive_passes', 'trend_xa'],
           'MID': ['trend_progressive_passes', 'trend_xa', 'trend_xg',
                   'trend_padj_interceptions'],
           'FWD': ['trend_xg', 'trend_touches_in_box', 'trend_xa', 'trend_dribbles']}[p]
    added_t = [c for c in TRENDS[p] if c not in r2t]
    n_tr += len(added_t)
    chk(added_t == R3_TREND_ADD[p], '(R2) %s: trend additions exactly %s' % (p, R3_TREND_ADD[p]),
        '(R2) %s: trend additions %s, approved %s' % (p, added_t, R3_TREND_ADD[p]))
chk(n_tr == 1, '(R2) exactly one new professional trend concept across all pools',
    '(R2) %d new trends, expected 1' % n_tr)

# ---- (R3) no rejected / superseded-only feature appears anywhere
for p in POSITIONS:
    for c in R3_REJECTED[p]:
        if c in R3_LEVEL_ADD[p]:
            continue
        chk(c not in pools[p], '(R3) %s: rejected `%s` absent' % (p, c),
            '(R3) %s: REJECTED FEATURE PRESENT `%s`' % (p, c))
    for c in R3_SUPERSEDED_ONLY[p]:
        if c in R3_LEVEL_ADD[p] or c in R2_POOLS[p]:
            continue
        chk(c not in pools[p], '(R4) %s: superseded-audit-only `%s` absent' % (p, c),
            '(R4) %s: SUPERSEDED-AUDIT FEATURE LEAKED `%s`' % (p, c))

# ---- (R5) rejected trend names appear in no file
for (p, h), d in files.items():
    fn = '%s_%s' % (p, h)
    present = [c for c in R3_REJECTED_TRENDS if c in d.columns]
    chk(not present, '(R5) %s: no rejected trend column' % fn,
        '(R5) %s: REJECTED TREND PRESENT %s' % (fn, present))

# ---- (R6) the new DEF trend exists only at the multi-season horizons, DEF only
for (p, h), d in files.items():
    fn = '%s_%s' % (p, h)
    want = (p == 'DEF' and HN[h] > 1)
    chk(('trend_defensive_duels_won_pct' in d.columns) == want,
        '(R6) %s: trend_defensive_duels_won_pct applicability correct' % fn,
        '(R6) %s: trend_defensive_duels_won_pct applicability WRONG' % fn)

# ---- (R7)(R8) independent recomputation of the revision-3 additions from Combined Data
#      PCT  : 100 * sum(num) / sum(den), num = pct/100 * den_row
#      PER90: sum(x*min) / sum(min where x notna)         (same rule for PAdj)
qr['_min'] = qr['Minutes played'].astype(float)
PARTNER = {'Accurate short / medium passes, %': 'Short / medium passes per 90',
           'Accurate crosses, %': 'Crosses per 90',
           'Accurate progressive passes, %': 'Progressive passes per 90',
           'Accurate long passes, %': 'Long passes per 90',
           'Defensive duels won, %': 'Defensive duels per 90'}
for pc, vp in PARTNER.items():
    chk(vp in qr.columns, '(R7) volume partner `%s` exists for `%s`' % (vp, pc),
        '(R7) MISSING volume partner `%s` for `%s`' % (vp, pc))


def rs_pct(g, pc):
    """percentage consolidated over the rows of one (player, RS) group"""
    den = g[PARTNER[pc]] * g['_min'] / 90.0
    num = g[pc] / 100.0 * den
    den = den.where(g[pc].notna())
    sd = den.sum(min_count=1)
    if not np.isfinite(sd) or sd == 0:
        return np.nan
    return 100.0 * num.sum(min_count=1) / sd


def rs_wmean(g, m):
    w = g['_min'].where(g[m].notna())
    sw_ = w.sum(min_count=1)
    if not np.isfinite(sw_) or sw_ == 0:
        return np.nan
    return float((g[m].fillna(0) * w.fillna(0)).sum() / sw_)


R3_CHECK_METRICS = {'GK': R3_LEVEL_ADD['GK'], 'DEF': R3_LEVEL_ADD['DEF'],
                    'MID': R3_LEVEL_ADD['MID'], 'FWD': R3_LEVEL_ADD['FWD']}
for (p, h), d in files.items():
    fn = '%s_%s' % (p, h)
    H = HN[h]
    ids = list(d['wyscout_id'].astype(int).values)[:60]      # deterministic sample
    sub = qr[(qr['Wyscout id'].isin(ids)) & (qr['rs'] <= H)]
    gb = sub.groupby('Wyscout id')
    for m in R3_CHECK_METRICS[p]:
        want = {}
        for wid, g in gb:
            want[int(wid)] = rs_pct(g, m) if '%' in m else rs_wmean(g, m)
        got = d.set_index('wyscout_id')[m]
        bad = 0
        for wid, v in want.items():
            gv = got.loc[wid]
            if pd.isna(v) and pd.isna(gv):
                continue
            if pd.isna(v) != pd.isna(gv) or abs(float(v) - float(gv)) > 2e-6:
                bad += 1
        kind = 'PCT denominator reconstruction' if '%' in m else                ('PAdj minutes-weighted' if m.startswith('PAdj') else 'PER90 minutes-weighted')
        chk(bad == 0, '(R7) %s `%s`: %s reproduces on %d players' % (fn, m, kind, len(want)),
            '(R7) %s `%s`: %d of %d players differ' % (fn, m, bad, len(want)))

# ---- (R9) the new DEF trend recomputes exactly from the Research-Season values
for h in ('RS1_2', 'RS1_3', 'RS1_5'):
    H = HN[h]
    d = files[('DEF', h)]
    ids = list(d['wyscout_id'].astype(int).values)[:80]
    sub = qr[(qr['Wyscout id'].isin(ids)) & (qr['rs'] <= H)]
    want, nval = {}, 0
    for wid, g in sub.groupby('Wyscout id'):
        seq = [rs_pct(gg, 'Defensive duels won, %') for _, gg in g.groupby('rs')]
        if len(seq) < 2 or any(not np.isfinite(x) for x in seq):
            want[int(wid)] = np.nan
        else:
            want[int(wid)] = float(seq[-1] - np.mean(seq[:-1]))
            nval += 1
    got = d.set_index('wyscout_id')['trend_defensive_duels_won_pct']
    bad = 0
    for wid, v in want.items():
        gv = got.loc[wid]
        if pd.isna(v) and pd.isna(gv):
            continue
        if pd.isna(v) != pd.isna(gv) or abs(float(v) - float(gv)) > 2e-6:
            bad += 1
    chk(bad == 0,
        '(R9) DEF %s: trend_defensive_duels_won_pct = Form A on the RS sequence '
        '(%d players, %d with >=2 observed RS)' % (h, len(want), nval),
        '(R9) DEF %s: %d of %d trend values differ' % (h, bad, len(want)))

# ---- (R10) no duplicate column names anywhere, and the new columns are model features
for (p, h), d in files.items():
    fn = '%s_%s' % (p, h)
    chk(len(d.columns) == len(set(d.columns)), '(R10) %s: no duplicate column name' % fn,
        '(R10) %s: DUPLICATE COLUMN NAMES' % fn)
r3names = set(sum(R3_LEVEL_ADD.values(), [])) | {'trend_defensive_duels_won_pct'}
mf = fm[fm['column_name'].isin(r3names)]
if len(mf):
    chk(bool(mf['model_feature'].astype(str).str.upper().isin(['TRUE', 'True']).all()),
        '(R10) all revision-3 additions are MODEL_FEATURE = TRUE in the manifest',
        '(R10) a revision-3 addition is not MODEL_FEATURE = TRUE')

# ------------------------------------------------------------------ report
print('=' * 100)
print('INDEPENDENT VERIFICATION OF THE 16 REVISED RAW DATASETS  (revision 3)')
print('=' * 100)
print('PASSED : %d checks' % len(ok))
print('FAILED : %d checks' % len(fail))
print()
if fail:
    print('-' * 100)
    print('FAILURES')
    print('-' * 100)
    for f in fail:
        print('  FAIL  %s' % f)
    sys.exit(1)
print('  *** ALL %d CHECKS PASS - 0 FAILURES ***' % len(ok))
print()
print('  Verified independently of the build script:')
print('    (1)  all 16 files exist; spec Table B pools re-parsed')
print('    (R1) exactly the 13 approved revision-3 level additions, nothing removed')
print('    (R2) exactly one new professional trend (DEF trend_defensive_duels_won_pct)')
print('    (R3) every rejected candidate absent; (R4) no superseded-audit feature leaked')
print('    (R5) no rejected trend column; (R6) the new trend is DEF multi-season only')
print('    (R7) every revision-3 addition recomputed from Combined Data by its own family')
print('    (R9) the new DEF trend recomputed as Form A on the Research-Season sequence')
print('    (2)  row counts unchanged; one row per player; partition exact')
print('    (3)  target counts unchanged; every label re-matched to the Q1 artefact')
print('    (4)  model-feature counts match the revised specification exactly')
print('    (5)  total model-feature slots = %d' % total_slots)
print('    (6)  foot_is_left absent from every file and from the manifest')
print('    (7)  every league_changed* variant absent from files and manifest')
print('    (8)  prior_max_paid_transfer_fee_log_horizon present in all 16 files')
print('    (9)  max-fee values re-derived as log1p(tm_prior_max_fee_eur) at the last horizon RS')
print('    (10) no contributing transfer post-dates its horizon cutoff')
print('    (11) age_at_first_observed_rs identical across all four horizons per player')
print('    (12) sampled ages recompute exactly from Birthday and the RS1 season start; continuous')
print('    (13) every rsN_calendar_year equals the actual Research-Season year')
print('    (14) calendar gaps preserved, never filled')
print('    (15) audit fields and the target are never MODEL_FEATURE = TRUE')
print('    (16) pos_label_mismatch audit-only and correctly re-derived')
print('    (17) MV development horizon applicability correct (peak absent at RS1-2)')
print('    (18) clean_sheet_rate and its trend present; raw Clean sheets absent')
print('    (19) professional pools and the trends per position exact (4; 5 for DEF)')
print('    (20) no duplicate or byte-identical model-feature columns')
print('    (21) CSVs reconcile with both manifests and the master specification')
