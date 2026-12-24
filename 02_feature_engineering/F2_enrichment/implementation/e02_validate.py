# -*- coding: utf-8 -*-
"""
SHARED ENRICHED INFRASTRUCTURE - validation.

Every approved guarantee, asserted against the built datasets. Writes VALIDATION.txt.
Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import json
import hashlib
import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
CORE = os.path.join(STG, 'data', '_core')
FROZ = os.path.join(STG, 'data')
OLD = os.path.join(STG, 'enriched_v1_career_classification')
ROOT = os.path.join(STG, 'enriched')
DOUT = os.path.join(ROOT, 'data')

POS = ['GK', 'DEF', 'MID', 'FWD']
CLS = ['classification_A', 'classification_B']
NEW = ['market_value', 'destination_performance']
FAM = CLS + NEW
INJ = ['inj_count', 'inj_days_out', 'inj_max_days']
TMF = ['tm_prior_move_count', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
       'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date']

L = []
RES = []


def P(s=''):
    L.append(s)


def chk(group, name, ok, detail=''):
    RES.append({'group': group, 'check': name, 'pass': bool(ok), 'detail': detail})
    P('   [%s] %-72s %s' % ('PASS' if ok else 'FAIL', name, detail))


P('=' * 104)
P('SHARED ENRICHED INFRASTRUCTURE - VALIDATION')
P('=' * 104)

U = set(pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'), columns=['comp']).comp.unique())
MAN = json.load(open(os.path.join(ROOT, 'manifests', 'MANIFEST.json'), encoding='utf-8'))
MS = {(d['objective'], d['position'], d['setting']): d for d in MAN['datasets']}

# approved metric sets, from the approved classification reference
MET = {}
for pos in POS:
    c = list(pd.read_parquet(os.path.join(FROZ, 'classification_A',
                                          '%s_single.parquet' % pos)).columns)
    MET[pos] = set(x[6:] for x in c if x.startswith('avail_'))

# ============================================================ V1 integrity
P('\nV1. INTEGRITY - the frozen layer is untouched and pre-existing values are unchanged')
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            fz = os.path.join(FROZ, fam, '%s_%s.parquet' % (pos, st))
            en = os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st))
            a = pd.read_parquet(fz)
            b = pd.read_parquet(en)
            chk('V1', '%s/%s/%s rows preserved' % (fam, pos, st), len(a) == len(b),
                '%d == %d' % (len(a), len(b)))
            # every frozen column still present, and byte-identical unless deliberately corrected
            missing = [c for c in a.columns if c not in b.columns]
            chk('V1', '%s/%s/%s every frozen column retained' % (fam, pos, st), not missing,
                'missing %s' % missing[:4] if missing else '')
            corrected = set()
            if fam == 'destination_performance':
                corrected = {'comp_s', 'comp_d', 'tier_s', 'tier_d'} | set(INJ) | \
                            set('%s_s%d' % (c, k) for c in INJ for k in range(1, 6))
            diff = []
            for c in a.columns:
                if c in corrected or c not in b.columns:
                    continue
                x, y = a[c], b[c]
                if not x.equals(y):
                    if not (x.isna() | y.isna() | (x == y)).all():
                        diff.append(c)
            chk('V1', '%s/%s/%s pre-existing values unchanged' % (fam, pos, st), not diff,
                'changed %s' % diff[:4] if diff else '')

P('\n   classification relocation: every approved v1 column still holds its v1 VALUES')
P('   (The file sha256 no longer matches the v1 manifest, by design: v3 adds the Club Tier')
P('    columns. The guarantee is therefore asserted on content -- every v1 column, every row --')
P('    rather than on the file bytes, and the new sha256 is recorded in MANIFEST.json.)')
oldman = json.load(open(os.path.join(OLD, 'manifests', 'MANIFEST_v1.json'), encoding='utf-8'))
osha = {(d['family'], d['position'], d['setting']): d['sha256'] for d in oldman['datasets']}
for fam in CLS:
    for pos in POS:
        for st in ('single', 'multi'):
            v1 = pd.read_parquet(os.path.join(OLD, 'data', fam, '%s_%s.parquet' % (pos, st)))
            cur = pd.read_parquet(os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st)))
            miss = [c for c in v1.columns if c not in cur.columns]
            added = [c for c in cur.columns if c not in v1.columns]
            same = (not miss) and len(v1) == len(cur) and \
                int(pd.util.hash_pandas_object(v1[v1.columns], index=False).sum()) == \
                int(pd.util.hash_pandas_object(cur[v1.columns], index=False).sum())
            chk('V1', '%s/%s/%s v1 content identical' % (fam, pos, st), same,
                'all %d v1 columns; added %s' % (len(v1.columns), added))
            chk('V1', '%s/%s/%s only Club Tier was added' % (fam, pos, st),
                all(c.startswith('club_tier') for c in added),
                '%d added' % len(added))
            del v1, cur

# ============================================================ V2 populations, splits, targets
P('\nV2. POPULATIONS, PLAYER-GROUPED SPLITS AND TARGETS PRESERVED')
for fam in FAM:
    for st in ('single', 'multi'):
        ov = 0
        for pos in POS:
            a = pd.read_parquet(os.path.join(FROZ, fam, '%s_%s.parquet' % (pos, st)),
                                columns=['pid', 'split'])
            b = pd.read_parquet(os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st)),
                                columns=['pid', 'split'])
            chk('V2', '%s/%s/%s split assignment identical' % (fam, pos, st),
                a.split.equals(b.split), '%d rows' % len(b))
            ov += len(set(b.pid[b.split == 'development']) & set(b.pid[b.split == 'test']))
        chk('V2', '%s/%s no player in both splits' % (fam, st), ov == 0, '%d overlaps' % ov)

TGT = {'market_value': ['y_1', 'y_2', 'y_3']}
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            a = pd.read_parquet(os.path.join(FROZ, fam, '%s_%s.parquet' % (pos, st)))
            b = pd.read_parquet(os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st)))
            ys = [c for c in a.columns if c.startswith('y_') and not c.startswith('avail_y_')]
            same = all(a[c].equals(b[c]) for c in ys) if ys else True
            chk('V2', '%s/%s/%s targets byte-identical' % (fam, pos, st), same,
                '%d targets' % len(ys))

# ============================================================ V3 metric sets
P('\nV3. APPROVED POSITIONAL METRIC SETS PRESERVED EXACTLY')
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            c = list(pd.read_parquet(os.path.join(DOUT, fam,
                                                  '%s_%s.parquet' % (pos, st))).columns)
            av = set(x[6:] for x in c if x.startswith('avail_') and not x.startswith('avail_y_'))
            base = set(x.rsplit('_s', 1)[0] if (st == 'multi' and x.rsplit('_s', 1)[-1].isdigit())
                       else x for x in av)
            chk('V3', '%s/%s/%s metric set exact (%d)' % (fam, pos, st, len(MET[pos])),
                base == MET[pos], '' if base == MET[pos] else 'delta %s'
                % sorted(base ^ MET[pos])[:3])

# ============================================================ V4 league scope
P('\nV4. COMMON LEAGUE SCOPE - both sides inside the approved 131-league universe')
ncorr_total = 0
for pos in POS:
    for st in ('single', 'multi'):
        d = pd.read_parquet(os.path.join(DOUT, 'destination_performance',
                                         '%s_%s.parquet' % (pos, st)),
                            columns=['comp_s', 'comp_d', 'comp_s_raw', 'comp_d_raw',
                                     'tier_s', 'tier_d', 'league_scope_corrected'])
        chk('V4', 'dest/%s/%s comp_s inside the universe' % (pos, st),
            bool(d.comp_s.isin(U).all()), '%.4f' % d.comp_s.isin(U).mean())
        chk('V4', 'dest/%s/%s comp_d inside the universe' % (pos, st),
            bool(d.comp_d.isin(U).all()), '%.4f' % d.comp_d.isin(U).mean())
        nc = int(d.league_scope_corrected.sum())
        ncorr_total += nc
        chk('V4', 'dest/%s/%s corrected rows carry a tier' % (pos, st),
            bool(d.loc[d.league_scope_corrected, ['tier_s', 'tier_d']].notna().all().all())
            if nc else True, '%d corrected' % nc)
        chk('V4', 'dest/%s/%s original labels preserved in *_raw' % (pos, st),
            bool((~d.loc[d.league_scope_corrected, 'comp_s_raw'].isin(U)
                  | ~d.loc[d.league_scope_corrected, 'comp_d_raw'].isin(U)).all())
            if nc else True, '')
chk('V4', 'total league-descriptor corrections == 48', ncorr_total == 48, str(ncorr_total))

P('\n   affected observations: do their metrics and targets come only from the 131 competitions?')
pan = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                      columns=['pid', 'season', 'comp'])
PI = pan.set_index(['pid', 'season'])
for pos in POS:
    for st in ('single', 'multi'):
        d = pd.read_parquet(os.path.join(DOUT, 'destination_performance',
                                         '%s_%s.parquet' % (pos, st)))
        sub = d[d.league_scope_corrected]
        if not len(sub):
            continue
        scols = (['season_s'] if st == 'single'
                 else ['slot_s%d' % k for k in range(1, 6)])
        ok = True
        for sc in scols:
            s = sub[sc].dropna()
            if not len(s):
                continue
            idx = pd.MultiIndex.from_arrays([sub.loc[s.index, 'pid'], s.astype('Int64')])
            ok &= bool(PI.reindex(idx).comp.isin(U).all())
        idx = pd.MultiIndex.from_arrays([sub.pid, sub.season_d.astype('Int64')])
        okd = bool(PI.reindex(idx).comp.isin(U).all())
        chk('V4', 'dest/%s/%s corrected rows: source metric seasons in universe' % (pos, st),
            ok, '%d rows' % len(sub))
        chk('V4', 'dest/%s/%s corrected rows: target season in universe' % (pos, st), okd,
            '%d rows' % len(sub))

# ============================================================ V5 historical scope
P('\nV5. HISTORICAL PROFESSIONAL PERFORMANCE RESTRICTED TO THE APPROVED COMPETITIONS')
for fam in NEW:
    tot = inu = 0
    for pos in POS:
        d = pd.read_parquet(os.path.join(DOUT, fam, '%s_multi.parquet' % pos),
                            columns=['pid', 'depth'] + ['slot_s%d' % k for k in range(1, 6)])
        for k in range(1, 6):
            occ = d[(d['slot_s%d' % k].notna()) & (d.depth >= k)]
            if not len(occ):
                continue
            idx = pd.MultiIndex.from_arrays([occ.pid, occ['slot_s%d' % k].astype('Int64')])
            tot += len(occ)
            inu += int(PI.reindex(idx).comp.isin(U).sum())
    chk('V5', '%s every occupied slot resolves in-universe' % fam, tot == inu,
        '%s / %s' % (format(inu, ',d'), format(tot, ',d')))

# ============================================================ V6 enrichment and structure
P('\nV6. ENRICHMENT PRESENT, AND STRUCTURAL ABSENCE PRESERVED')
for fam in NEW:
    for pos in POS:
        for st in ('single', 'multi'):
            d = pd.read_parquet(os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st)))
            if st == 'single':
                need = ['pos_primary', 'pos_list'] + INJ + \
                       ['mv_season_end_eur', 'mv_season_start_eur']
                miss = [c for c in need if c not in d.columns]
                chk('V6', '%s/%s/single enrichment columns present' % (fam, pos), not miss,
                    'missing %s' % miss if miss else '%d added' % MS[(fam, pos, st)]['cols_added'])
            else:
                miss = [c + '_s%d' % k for k in range(1, 6)
                        for c in ['pos_primary', 'pos_list'] + INJ + TMF
                        + ['mv_season_end_eur', 'mv_season_start_eur'] if
                        (c + '_s%d' % k) not in d.columns]
                chk('V6', '%s/%s/multi enrichment columns present' % (fam, pos), not miss,
                    'missing %d' % len(miss) if miss else '%d added'
                    % MS[(fam, pos, st)]['cols_added'])
                bad = 0
                for k in range(1, 6):
                    absent = (d['slot_s%d' % k].isna()) | (d.depth < k)
                    if not absent.any():
                        continue
                    for c in ['pos_primary', 'inj_count', 'mv_season_end_eur'] + TMF[:2]:
                        cc = c + '_s%d' % k
                        if cc in d.columns:
                            bad += int(d.loc[absent, cc].notna().sum())
                chk('V6', '%s/%s/multi absent slots are NULL' % (fam, pos), bad == 0,
                    '%d violations' % bad)

P('\n   single-season setting carries no career history')
for fam in FAM:
    for pos in POS:
        c = list(pd.read_parquet(os.path.join(DOUT, fam, '%s_single.parquet' % pos)).columns)
        bad = [x for x in c if x.startswith('tm_prior_')]
        chk('V6', '%s/%s/single has no tm_prior_* column' % (fam, pos), not bad,
            '%s' % bad[:3] if bad else '')

# ============================================================ V7 temporal validity
P('\nV7. TEMPORAL VALIDITY - nothing retained post-dates its row prediction cutoff')
W = pd.read_csv(os.path.join(BASE, '_seasons_dates_mapping', 'map_season_windows.csv'),
                encoding='utf-8-sig')
W['transfer_history_cutoff'] = pd.to_datetime(W.transfer_history_cutoff)
CUTMAX = W.groupby('year').transfer_history_cutoff.max()
for fam in NEW:
    ccol = 'mv_anchor_season_end' if fam == 'market_value' else 'transfer_cutoff'
    for pos in POS:
        d = pd.read_parquet(os.path.join(DOUT, fam, '%s_multi.parquet' % pos),
                            columns=['pid', 'depth', ccol]
                            + ['slot_s%d' % k for k in range(1, 6)]
                            + ['tm_prior_move_count_s%d' % k for k in range(1, 6)])
        cut = pd.to_datetime(d[ccol])
        bad = 0
        for k in range(1, 6):
            occ = (d['slot_s%d' % k].notna()) & (d.depth >= k)
            if not occ.any():
                continue
            sc = d['slot_s%d' % k].map(CUTMAX)
            late = occ & (sc > cut)
            bad += int(d.loc[late, 'tm_prior_move_count_s%d' % k].notna().sum())
        chk('V7', '%s/%s/multi guarded transfer slots are NULL' % (fam, pos), bad == 0,
            '%d retained past the cutoff' % bad)

P('')
P('   destination injuries are resolved over the CUTOFF-CLIPPED window')
P('   MEASURED: the source uses OVERLAP membership - a spell beginning before the season but')
P('   continuing into it does count. Reproduction against the source on the full window is')
P('   0.9952-0.9997 for overlap versus 0.9782-0.9867 for start-date membership, so the clipped')
P('   recomputation uses overlap and stays consistent with the approved classification layer.')
IJ = pd.read_csv(os.path.join(BASE, 'Values_Transfers_Injuries', 'injuries.csv'),
                 encoding='utf-8-sig', low_memory=False)
IJ['frm'] = pd.to_datetime(IJ['from'], format='%d/%m/%Y', errors='coerce')
IJ['unt'] = pd.to_datetime(IJ['until'], format='%d/%m/%Y', errors='coerce')
IJ = IJ[IJ.frm.notna()].copy()
SPL = pd.concat([
    IJ.assign(pid='TM' + IJ.transfermarkt_id.astype('Int64').astype(str))[['pid', 'frm', 'unt']],
    IJ.assign(pid='WY' + IJ.wyscout_id.astype('Int64').astype(str))[['pid', 'frm', 'unt']],
]).dropna(subset=['pid']).drop_duplicates()
SPL = SPL[~SPL.pid.str.endswith('<NA>')].reset_index(drop=True)
PS = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'season_start', 'season_end']).set_index(
                         ['pid', 'season'])


def recompute(pid, season, cutoff):
    key = pd.DataFrame({'pid': pid, 'season': pd.Series(season).astype('Int64')})
    idx = pd.MultiIndex.from_arrays([key.pid, key.season])
    w = PS.reindex(idx)
    ws = pd.to_datetime(w.season_start.values)
    we = pd.Series(np.minimum(pd.to_datetime(w.season_end.values).values,
                              pd.to_datetime(pd.Series(cutoff).values).values))
    q = pd.DataFrame({'row': np.arange(len(key)), 'pid': key.pid.values, 'ws': ws,
                      'we': we.values})
    j = q.merge(SPL, on='pid', how='left')
    j = j[j.frm.notna() & j.ws.notna() & j.we.notna()].copy()
    end = j.unt.where(j.unt.notna(), j.we)
    lo = np.maximum(j.frm.values, j.ws.values)
    hi = np.minimum(end.values, j.we.values)
    dd = (pd.to_datetime(hi) - pd.to_datetime(lo)).days + 1
    j = j.assign(days=np.where(dd > 0, dd, 0))
    leaked = int(((j.frm > j.we) & (j.days > 0)).sum())
    j = j[j.days > 0]
    g = j.groupby('row').days.agg(['size', 'sum', 'max'])
    o = pd.DataFrame(index=np.arange(len(key)))
    o['inj_count'] = g['size'].reindex(o.index).fillna(0).astype(int)
    o['inj_days_out'] = g['sum'].reindex(o.index).fillna(0).astype(int)
    o['inj_max_days'] = g['max'].reindex(o.index).fillna(0).astype(int)
    return o, leaked


for pos in POS:
    d = pd.read_parquet(os.path.join(DOUT, 'destination_performance', '%s_single.parquet' % pos),
                        columns=['pid', 'season_s', 'season_end_s', 'transfer_cutoff'] + INJ)
    tc = pd.to_datetime(d.transfer_cutoff)
    got, leaked = recompute(d.pid.values, d.season_s.values, tc)
    for c in INJ:
        stored = d[c].fillna(0).astype(int).values
        chk('V7', 'dest/%s/single %s reproduces the clipped window' % (pos, c),
            bool((stored == got[c].values).all()),
            'exact %.6f over %d rows' % ((stored == got[c].values).mean(), len(d)))
    chk('V7', 'dest/%s/single no spell starting after the cutoff contributes days' % pos,
        leaked == 0, '%d contributing' % leaked)
    unc, _ = recompute(d.pid.values, d.season_s.values, pd.to_datetime(d.season_end_s))
    nch = int((unc.inj_days_out.values != got.inj_days_out.values).sum())
    P('      the clip changed inj_days_out on %d of %d rows (%.4f) against the full season window'
      % (nch, len(d), nch / len(d)))
P('\n   market value: the authoritative season-end value equals the approved target baseline')
for pos in POS:
    d = pd.read_parquet(os.path.join(DOUT, 'market_value', '%s_single.parquet' % pos),
                        columns=['mv_anchor_eur', 'mv_season_end_eur', 'mv_season_start_eur'])
    eq = float((d.mv_season_end_eur == d.mv_anchor_eur).mean())
    chk('V7', 'mv/%s/single mv_season_end_eur == mv_anchor_eur' % pos, eq == 1.0,
        '%.6f' % eq)
    chk('V7', 'mv/%s/single mv_season_end_eur complete' % pos,
        bool(d.mv_season_end_eur.notna().all()), '%.4f non-null'
        % d.mv_season_end_eur.notna().mean())

# ============================================================ V8 no outcome leakage
P('\nV8. PROHIBITED INFORMATION CANNOT REACH A CANDIDATE LIST')
spec_path = os.path.join(ROOT, 'INPUT_SPECIFICATION.json')
if os.path.exists(spec_path):
    SPEC = json.load(open(spec_path, encoding='utf-8'))
    nleak = 0
    for key, cell in SPEC['cells'].items():
        pi = set(cell['predictive_inputs'])
        bad = [c for c in pi
               if c.startswith(('y_', 'avail_y_', 'ctx_', 'dst_'))
               or c in ('minutes_d', 'matches_d', 'n_comps_d', 'tier_best_d', 'pos_primary_d',
                        'age_d', 'multi_club_season_d', 'pos_destination_season',
                        'weight', 'birth_country', 'inj_games_missed', 'tm_prior_paid_sale',
                        'tm_identity_present', 'contract_expires', 'on_loan', 'player_name')]
        nleak += len(bad)
        if bad:
            P('      LEAK in %s: %s' % (key, bad[:6]))
    chk('V8', 'no prohibited column in any predictive_inputs list', nleak == 0,
        '%d cells / %d leaks' % (len(SPEC['cells']), nleak))
    # counts
    # v3:   +1 candidate per observed season (club_tier / club_tier_sN), so +1 at depth 1, +k at k.
    # v3.1: destination_performance carries 2 further row-level candidates, the known destination
    #       environment tier_d and club_tier_d, at every depth and in both settings.
    EXP = {'GK': {1: 33, 2: 76, 3: 113, 5: 187}, 'DEF': {1: 84, 2: 178, 3: 266, 5: 442},
           'MID': {1: 84, 2: 178, 3: 266, 5: 442}, 'FWD': {1: 81, 2: 172, 3: 257, 5: 427}}
    DEST_EXTRA = 2
    for key, cell in SPEC['cells'].items():
        fam, pos, st = key.split('/')
        want = EXP[pos][1] if st == 'single' else EXP[pos][5]
        if fam == 'destination_performance':
            want += DEST_EXTRA
        chk('V8', '%s candidate count == %d' % (key, want), len(cell['predictive_inputs']) == want,
            '%d' % len(cell['predictive_inputs']))
        if cell['predictive_inputs_by_depth']:
            for dp, lst in cell['predictive_inputs_by_depth'].items():
                w = EXP[pos][int(dp)] + (DEST_EXTRA if fam == 'destination_performance' else 0)
                chk('V8', '%s depth-%s candidate count == %d' % (key, dp, w), len(lst) == w,
                    '%d' % len(lst))
else:
    P('   (INPUT_SPECIFICATION.json not yet written - rerun after e03)')

# ============================================================ V9 Club Tier
P('\nV9. CLUB TIER - exactly one per observed season, plus one destination value; never imputed')
CTR = pd.read_parquet(os.path.join(STG, '..', 'club_tier', 'data', 'club_tier.parquet'),
                      columns=['club', 'season', 'comp', 'club_tier'])
CTK = CTR.dropna(subset=['club_tier']).set_index(['club', 'season', 'comp']).club_tier.astype(int)


def ct_expected(df, ck, sk, pk):
    idx = pd.MultiIndex.from_arrays([df[ck].astype('object'),
                                     pd.to_numeric(df[sk], errors='coerce').astype('Int64'),
                                     df[pk].astype('object')])
    return pd.Series(CTK.reindex(idx).to_numpy(), index=df.index, dtype='Float64')


CT_PLAN = {
    ('classification_A', 'single'): [('club_tier', 'club', 'cutoff_season', 'comp')],
    ('classification_B', 'single'): [('club_tier', 'club', 'slot_rs1', 'comp')],
    ('market_value', 'single'): [('club_tier', 'club', 'season', 'comp')],
    ('destination_performance', 'single'): [('club_tier', 'club_s', 'season_s', 'comp_s'),
                                            ('club_tier_d', 'club_d', 'season_d', 'comp_d')]}
for _f in ['classification_A', 'classification_B', 'market_value', 'destination_performance']:
    _sk = 'slot_rs%d' if _f == 'classification_B' else 'slot_s%d'
    _p = []
    for _n in range(1, 6):
        if _f == 'destination_performance' and _n == 1:
            _p.append(('club_tier_s1', 'club_s', 'season_s', 'comp_s'))
        else:
            _p.append(('club_tier_s%d' % _n, 'club_s%d' % _n, _sk % _n, 'comp_s%d' % _n))
    if _f == 'destination_performance':
        _p.append(('club_tier_d', 'club_d', 'season_d', 'comp_d'))
    CT_PLAN[(_f, 'multi')] = _p

CTSUM = []
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            d = pd.read_parquet(os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st)))
            spec = CT_PLAN[(fam, st)]
            cols = [c for c, _, _, _ in spec]
            chk('V9', '%s/%s/%s club tier columns present' % (fam, pos, st),
                all(c in d.columns for c in cols), ', '.join(cols))
            chk('V9', '%s/%s/%s club tier is nullable Int8 in {1,2,3,4}' % (fam, pos, st),
                all(str(d[c].dtype) == 'Int8' for c in cols)
                and all(d[c].dropna().isin([1, 2, 3, 4]).all() for c in cols))
            # the attached value is exactly what the resource holds for that club reference
            wrong, occupied, filled = 0, 0, 0
            for newc, ck, sk, pk in spec:
                exp = ct_expected(d, ck, sk, pk)
                got = d[newc].astype('Float64')
                wrong += int(((exp.notna() | got.notna()) & (exp != got)).sum())
                occ = d[ck].notna() & pd.to_numeric(d[sk], errors='coerce').notna() & d[pk].notna()
                occupied += int(occ.sum())
                filled += int(d[newc].notna().sum())
            chk('V9', '%s/%s/%s every value matches the resource' % (fam, pos, st), wrong == 0,
                '%d mismatches' % wrong)
            # a tier may appear ONLY where the club reference is occupied -- never invented
            inv = 0
            for newc, ck, sk, pk in spec:
                occ = d[ck].notna() & pd.to_numeric(d[sk], errors='coerce').notna() & d[pk].notna()
                inv += int((d[newc].notna() & ~occ).sum())
            chk('V9', '%s/%s/%s no tier on an unoccupied slot' % (fam, pos, st), inv == 0,
                '%d invented' % inv)
            CTSUM.append(dict(objective=fam, pos=pos, setting=st, rows=len(d),
                              columns=len(cols), occupied=occupied, filled=filled))
            del d

CTS = pd.DataFrame(CTSUM)
CTS['rate'] = CTS.filled / CTS.occupied
CTS.to_csv(os.path.join(ROOT, 'manifests', 'club_tier_coverage.csv'), index=False,
           encoding='utf-8-sig')
P('')
P('   COVERAGE OF THE ATTACHED CLUB TIER (occupied club references only)')
P('   %-26s %-7s %10s %12s %12s %9s' % ('objective', 'setting', 'rows', 'occupied', 'with a tier',
                                        'rate'))
P('   ' + '-' * 90)
for (fam, st), g in CTS.groupby(['objective', 'setting']):
    P('   %-26s %-7s %10s %12s %12s %9.4f'
      % (fam, st, format(int(g.rows.sum()), ',d'), format(int(g.occupied.sum()), ',d'),
         format(int(g.filled.sum()), ',d'), g.filled.sum() / g.occupied.sum()))
P('   ' + '-' * 90)
P('   %-26s %-7s %10s %12s %12s %9.4f'
  % ('ALL 32 DATASETS', '', format(int(CTS.rows.sum()), ',d'),
     format(int(CTS.occupied.sum()), ',d'), format(int(CTS.filled.sum()), ',d'),
     CTS.filled.sum() / CTS.occupied.sum()))
chk('V9', 'attached club tiers == the standalone resource mapping (1,239,692)',
    int(CTS.filled.sum()) == 1239692, format(int(CTS.filled.sum()), ',d'))

# complete-row coverage: every occupied reference on the row carries a tier
P('')
P('   COMPLETE-ROW COVERAGE (every occupied club reference on the row carries a tier)')
RW = []
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            d = pd.read_parquet(os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st)))
            ok = pd.Series(True, index=d.index)
            for newc, ck, sk, pk in CT_PLAN[(fam, st)]:
                occ = d[ck].notna() & pd.to_numeric(d[sk], errors='coerce').notna() & d[pk].notna()
                ok &= (~occ) | d[newc].notna()
            RW.append(dict(objective=fam, pos=pos, setting=st, rows=len(d),
                           complete=int(ok.sum())))
            del d
RWD = pd.DataFrame(RW)
RWD.to_csv(os.path.join(ROOT, 'manifests', 'club_tier_complete_rows.csv'), index=False,
           encoding='utf-8-sig')
for (fam, st), g in RWD.groupby(['objective', 'setting']):
    P('      %-26s %-7s %10s rows, %10s complete  (%.4f)'
      % (fam, st, format(int(g.rows.sum()), ',d'), format(int(g.complete.sum()), ',d'),
         g.complete.sum() / g.rows.sum()))
P('      %-26s %-7s %10s rows, %10s complete  (%.4f)'
  % ('ALL 32 DATASETS', '', format(int(RWD.rows.sum()), ',d'),
     format(int(RWD.complete.sum()), ',d'), RWD.complete.sum() / RWD.rows.sum()))
chk('V9', 'both classification objectives are complete on every observation',
    bool((RWD[RWD.objective.str.startswith('classification')].complete
          == RWD[RWD.objective.str.startswith('classification')].rows).all()))
chk('V9', 'complete-row coverage over all 32 datasets == 0.9937',
    abs(RWD.complete.sum() / RWD.rows.sum() - 0.9937) < 0.0002,
    '%.4f' % (RWD.complete.sum() / RWD.rows.sum()))

# the registry and specification agree with what is on disk
REG = pd.read_csv(os.path.join(ROOT, 'FIELD_ROLE_REGISTRY.csv'), encoding='utf-8-sig')
ctreg = REG[REG.column.str.startswith('club_tier', na=False)]
chk('V9', 'registry carries 104 club tier fields', len(ctreg) == 104, '%d' % len(ctreg))
chk('V9', 'club_tier / club_tier_sN are predictive_input',
    bool((ctreg[~ctreg.column.str.endswith('_d')].role == 'predictive_input').all()),
    '%d fields' % int((~ctreg.column.str.endswith('_d')).sum()))
# v3.1: the KNOWN destination environment is a direct raw candidate input, treated equivalently to
# the source-side tier and club_tier. The destination OUTCOME columns remain prohibited.
ctd = ctreg[ctreg.column.str.endswith('_d')]
chk('V9', 'club_tier_d is a predictive_input in all 8 destination cells',
    bool((ctd.role == 'predictive_input').all()) and len(ctd) == 8
    and bool(ctd.may_be_model_input.all()), '%d fields' % len(ctd))
tdreg = REG[(REG.column == 'tier_d')]
chk('V9', 'tier_d is a predictive_input in all 8 destination cells',
    bool((tdreg.role == 'predictive_input').all()) and len(tdreg) == 8
    and bool(tdreg.may_be_model_input.all()), '%d fields' % len(tdreg))
for _c in ['tier_d', 'club_tier_d']:
    inspec = sum(1 for k, v in SPEC['cells'].items()
                 if k.startswith('destination_performance') and _c in v['predictive_inputs'])
    chk('V9', '%s in predictive_inputs of all 8 destination cells' % _c, inspec == 8,
        '%d cells' % inspec)
    notelse = sum(1 for k, v in SPEC['cells'].items()
                  if not k.startswith('destination_performance') and _c in v['predictive_inputs'])
    chk('V9', '%s is a candidate ONLY for destination_performance' % _c, notelse == 0,
        '%d other cells' % notelse)
# the destination OUTCOME columns must NOT have followed them in
dest_outcome = ['minutes_d', 'matches_d', 'n_comps_d', 'tier_best_d', 'pos_primary_d', 'age_d',
                'multi_club_season_d', 'pos_destination_season', 'dst_minutes', 'dst_matches']
nleak_d = sum(1 for k, v in SPEC['cells'].items() for c in v['predictive_inputs']
              if c in dest_outcome)
chk('V9', 'no destination OUTCOME column became an input', nleak_d == 0, '%d leaks' % nleak_d)
# league and club identity stays reference information only, on both sides
ident = ['comp', 'club', 'comp_s', 'club_s', 'comp_d', 'club_d', 'club_key_s', 'club_key_d',
         'club_family_s', 'club_family_d', 'comp_s_raw', 'comp_d_raw'] + \
        ['comp_s%d' % n for n in range(1, 6)] + ['club_s%d' % n for n in range(1, 6)]
nident = sum(1 for k, v in SPEC['cells'].items() for c in v['predictive_inputs'] if c in ident)
chk('V9', 'no league or club IDENTITY is a predictive input', nident == 0, '%d leaks' % nident)
chk('V9', 'identity fields are registered as reference information',
    bool((REG[REG.column.isin(ident)].may_be_model_input == False).all()),
    '%d registry rows' % int(REG.column.isin(ident).sum()))
chk('V9', 'no alternative tier feature was added',
    not bool(REG.column.str.contains(
        'club_tier_minutes|club_tier_n_clubs|club_strength|strength_measure|gs_per_match|'
        'gd_per_match|squad_value', na=False).any()))

# ============================================================ summary
P('')
P('=' * 104)
df = pd.DataFrame(RES)
P('TOTAL CHECKS %d   PASSED %d   FAILED %d' % (len(df), int(df['pass'].sum()),
                                               int((~df['pass']).sum())))
for g, sub in df.groupby('group'):
    P('   %-4s %4d checks, %d failed' % (g, len(sub), int((~sub['pass']).sum())))
if int((~df['pass']).sum()):
    P('')
    P('FAILURES:')
    for _, r in df[~df['pass']].iterrows():
        P('   %s | %s | %s' % (r.group, r.check, r.detail))
P('=' * 104)

os.makedirs(ROOT, exist_ok=True)
open(os.path.join(ROOT, 'VALIDATION.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
df.to_csv(os.path.join(ROOT, 'manifests', 'validation_results.csv'), index=False,
          encoding='utf-8-sig')
print('\n'.join(L[-40:]))
print('\nwritten: VALIDATION.txt')
