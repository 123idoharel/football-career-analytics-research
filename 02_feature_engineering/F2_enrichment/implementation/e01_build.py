# -*- coding: utf-8 -*-
"""
SHARED ENRICHED INFRASTRUCTURE - build.

Produces 32 datasets under enriched/data/<objective>/<POS>_<setting>.parquet:

  classification_A, classification_B  RELOCATED unchanged from the approved v1 layer.
                                      Not rebuilt; sha256 verified against MANIFEST_v1.json.
  market_value, destination_performance
                                      BUILT additively from the frozen Stage 1 datasets.

The frozen Stage 1 datasets are opened read-only and are never written to.

Additive enrichment, per occupied slot (NULL on a structurally absent slot):
    both settings : pos_primary, pos_list, inj_count, inj_days_out, inj_max_days
    multi only    : tm_prior_move_count, tm_prior_paid_transfer_count, tm_prior_max_fee_eur,
                    tm_prior_max_fee_date, tm_prior_last_paid_fee_eur, tm_prior_last_paid_date

Resolution rule (unchanged from the approved classification layer): every enrichment field is read
from the SINGLE in-scope spell with the most minutes, so fee/date pairs stay coherent and no field
is maximised across spells.

Objective-specific, as approved:
  * market_value          mv_season_end_eur   = s03_valuations.mv_end_eur (authoritative)
                          mv_season_start_eur = coalesce(s03_valuations, panel) + provenance
  * destination_performance
                          48 league-descriptor corrections, originals kept in *_raw with a
                          league_scope_corrected flag
                          injuries recomputed over the CUTOFF-CLIPPED window
                          [season_start, min(season_end, transfer_cutoff)]
                          uniform per-row temporal guard on the transfer block

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import json
import shutil
import hashlib
import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
CORE = os.path.join(STG, 'data', '_core')
OLD = os.path.join(STG, 'enriched_v1_career_classification')
ROOT = os.path.join(STG, 'enriched')
DOUT = os.path.join(ROOT, 'data')
LOG = []


def P(*a):
    s = ' '.join(str(x) for x in a)
    LOG.append(s)
    print(s)


POS = ['GK', 'DEF', 'MID', 'FWD']
CLS = ['classification_A', 'classification_B']
NEW = ['market_value', 'destination_performance']
INJ = ['inj_count', 'inj_days_out', 'inj_max_days']
TMF = ['tm_prior_move_count', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
       'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date']
BOTH = ['pos_primary', 'pos_list'] + INJ
MAN = {'version': 'v2', 'built': pd.Timestamp.today().strftime('%Y-%m-%d'),
       'source': 'stage_01_data_construction/data (frozen, read-only)',
       'classification_source': 'enriched_v1_career_classification (relocated unchanged)',
       'datasets': []}

P('=' * 100)
P('SHARED ENRICHED INFRASTRUCTURE - BUILD')
P('=' * 100)

os.makedirs(DOUT, exist_ok=True)

# ================================================================ 0. relocate classification
P('\n0. RELOCATING the approved classification layer (not rebuilding)')
oldman = json.load(open(os.path.join(OLD, 'manifests', 'MANIFEST_v1.json'), encoding='utf-8'))
oldsha = {(d['family'], d['position'], d['setting']): d['sha256'] for d in oldman['datasets']}
nmoved = 0
for fam in CLS:
    os.makedirs(os.path.join(DOUT, fam), exist_ok=True)
    for pos in POS:
        for st in ('single', 'multi'):
            src = os.path.join(OLD, 'data', fam, '%s_%s.parquet' % (pos, st))
            dst = os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st))
            h_before = hashlib.sha256(open(src, 'rb').read()).hexdigest()
            assert h_before == oldsha[(fam, pos, st)], ('v1 manifest mismatch', fam, pos, st)
            shutil.copy2(src, dst)
            h_after = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
            assert h_after == h_before, ('relocation altered the file', fam, pos, st)
            d = pd.read_parquet(dst, columns=['pid', 'split'])
            MAN['datasets'].append({
                'objective': fam, 'position': pos, 'setting': st, 'rows': int(len(d)),
                'players': int(d.pid.nunique()),
                'development': int((d.split == 'development').sum()),
                'test': int((d.split == 'test').sum()),
                'sha256': h_after, 'origin': 'relocated_unchanged_from_v1',
                'path': 'enriched/data/%s/%s_%s.parquet' % (fam, pos, st)})
            nmoved += 1
P('   relocated %d datasets, every sha256 verified identical to MANIFEST_v1.json' % nmoved)

# ================================================================ 1. enrichment source table
P('\n1. PER-PLAYER-SEASON ENRICHMENT TABLE over the approved 131-league universe')
sp = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'wy', 'season', 'comp', 'club', 'src_file',
                              'minutes', 'pos_primary', 'pos_list'])
sp['wy'] = sp.wy.astype(str)
U = set(sp.comp.unique())
P('   approved universe                 : %d competitions' % len(U))
P('   in-scope spells                   : %s' % format(len(sp), ',d'))

files = sorted(sp.src_file.unique())
frames = []
for f in files:
    d = pd.read_csv(os.path.join(CD, f), usecols=['Wyscout id'] + INJ + TMF,
                    encoding='utf-8-sig')
    d['src_file'] = f
    frames.append(d)
raw = pd.concat(frames, ignore_index=True).rename(columns={'Wyscout id': 'wy'})
raw['wy'] = raw.wy.astype(str)
dup = int(raw.duplicated(['src_file', 'wy'], keep=False).sum())
raw = raw.drop_duplicates(['src_file', 'wy'], keep='first')
P('   Combined Data files read          : %s' % format(len(frames), ',d'))
P('   duplicate (file, wy) rows dropped : %d  (keep-first, the rule s01 itself applies)' % dup)

m = sp.merge(raw, on=['src_file', 'wy'], how='left')
P('   spells that joined a source row   : %s / %s (%.4f)'
  % (format(int(m.tm_prior_move_count.notna().sum()), ',d'), format(len(m), ',d'),
     float(m.tm_prior_move_count.notna().mean())))

top = (m.sort_values(['minutes', 'src_file'], ascending=[False, True])
       .drop_duplicates(['pid', 'season'], keep='first'))
ENR = top[['pid', 'season'] + BOTH + TMF].copy()
for c in INJ + ['tm_prior_move_count', 'tm_prior_paid_transfer_count']:
    ENR[c] = pd.to_numeric(ENR[c], errors='coerce').astype('Int32')
for c in ['tm_prior_max_fee_eur', 'tm_prior_last_paid_fee_eur']:
    ENR[c] = pd.to_numeric(ENR[c], errors='coerce').astype('float64')
for c in ['tm_prior_max_fee_date', 'tm_prior_last_paid_date']:
    ENR[c] = pd.to_datetime(ENR[c], errors='coerce')
P('   player-seasons in the table       : %s' % format(len(ENR), ',d'))
nsp = m.groupby(['pid', 'season']).size()
P('   built from >1 in-scope spell      : %s (%.4f)'
  % (format(int((nsp > 1).sum()), ',d'), float((nsp > 1).mean())))
ENRi = ENR.set_index(['pid', 'season'])

# ================================================================ 2. authoritative valuations
P('\n2. AUTHORITATIVE SEASON-END AND SEASON-START VALUATIONS')
V = pd.read_parquet(os.path.join(CORE, 's03_valuations.parquet'),
                    columns=['pid', 'season', 'mv_end_eur', 'mv_start_eur', 'mv_end_date',
                             'mv_start_date', 'season_end'])
PAN = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                      columns=['pid', 'season', 'mv_end_eur', 'mv_start_eur',
                               'season_start', 'season_end', 'comp', 'tier'])
VAL = V.rename(columns={'mv_end_eur': 'v_end', 'mv_start_eur': 'v_start',
                        'season_end': 'v_season_end', 'mv_end_date': 'v_end_date',
                        'mv_start_date': 'v_start_date'}).merge(
    PAN[['pid', 'season', 'mv_start_eur']].rename(columns={'mv_start_eur': 'p_start'}),
    on=['pid', 'season'], how='outer')
VAL['mv_season_end_eur'] = VAL.v_end
VAL['mv_season_start_eur'] = VAL.v_start.where(VAL.v_start.notna(), VAL.p_start)
VAL['mv_season_start_source'] = np.where(
    VAL.v_start.notna(), 'valuation_table',
    np.where(VAL.p_start.notna(), 'player_season_panel', None))
P('   s03_valuations rows               : %s' % format(len(V), ',d'))
P('   season-end  non-null              : %.4f' % VAL.mv_season_end_eur.notna().mean())
P('   season-start non-null             : %.4f  (valuation table %.4f / panel fallback %.4f)'
  % (VAL.mv_season_start_eur.notna().mean(),
     float((VAL.mv_season_start_source == 'valuation_table').mean()),
     float((VAL.mv_season_start_source == 'player_season_panel').mean())))
VAL['v_end_date'] = pd.to_datetime(VAL.v_end_date, errors='coerce')
VAL['v_start_date'] = pd.to_datetime(VAL.v_start_date, errors='coerce')
VALi = VAL.set_index(['pid', 'season'])[
    ['mv_season_end_eur', 'mv_season_start_eur', 'mv_season_start_source',
     'v_end_date', 'v_start_date']]

# ================================================================ 3. league-scope corrections
P('\n3. LEAGUE-SCOPE CORRECTION MAP (club-season -> in-universe competition and tier)')
k = sp.pid + '|' + sp.season.astype(str) + '|' + sp.club.astype(str)
CS = sp.assign(k=k).groupby('k').agg(comp=('comp', 'first'), tier=('tier', 'first')) \
    if 'tier' in sp.columns else None
if CS is None:
    sp2 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                          columns=['pid', 'season', 'comp', 'tier', 'club'])
    sp2['k'] = sp2.pid + '|' + sp2.season.astype(str) + '|' + sp2.club.astype(str)
    CS = sp2.groupby('k').agg(comp=('comp', 'first'), tier=('tier', 'first'))
P('   club-seasons in the universe      : %s' % format(len(CS), ',d'))


def club_fix(pids, seasons, clubs):
    kk = (pd.Series(pids).astype(str).values + '|'
          + pd.Series(seasons).astype('Int64').astype(str).values + '|'
          + pd.Series(clubs).astype(str).values)
    r = CS.reindex(kk)
    return r.comp.values, r.tier.values


# ================================================================ 4. injury spells
P('\n4. INJURY SPELL TABLE for the cutoff-clipped destination recomputation')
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
P('   dated injury records              : %s' % format(len(IJ), ',d'))
P('   player-keyed injury spells        : %s' % format(len(SPL), ',d'))
PANi = PAN.set_index(['pid', 'season'])


def clipped_injuries(pid, season, cutoff):
    """inj_count / inj_days_out / inj_max_days over [season_start, min(season_end, cutoff)]."""
    key = pd.DataFrame({'pid': pid, 'season': pd.Series(season).astype('Int64')})
    idx = pd.MultiIndex.from_arrays([key.pid, key.season])
    w = PANi.reindex(idx)
    ws = pd.to_datetime(w.season_start.values)
    we = pd.to_datetime(w.season_end.values)
    cut = pd.to_datetime(pd.Series(cutoff).values)
    we = pd.Series(np.minimum(we.values, cut.values))
    q = pd.DataFrame({'row': np.arange(len(key)), 'pid': key.pid.values,
                      'ws': ws, 'we': we.values})
    j = q.merge(SPL, on='pid', how='left')
    ok = j.frm.notna() & j.ws.notna() & j.we.notna()
    j = j[ok].copy()
    # overlap of [frm, unt] with [ws, we]; an unresolved spell is treated as open-ended,
    # clipped at the window end, so no post-cutoff "until" is ever consulted
    end = j.unt.where(j.unt.notna(), j.we)
    lo = np.maximum(j.frm.values, j.ws.values)
    hi = np.minimum(end.values, j.we.values)
    days = (pd.to_datetime(hi) - pd.to_datetime(lo)).days + 1
    j['days'] = np.where(days > 0, days, 0)
    j = j[j.days > 0]
    g = j.groupby('row').days.agg(['size', 'sum', 'max'])
    out = pd.DataFrame(index=np.arange(len(key)))
    out['inj_count'] = g['size'].reindex(out.index).fillna(0).astype('Int32')
    out['inj_days_out'] = g['sum'].reindex(out.index).fillna(0).astype('Int32')
    out['inj_max_days'] = g['max'].reindex(out.index).fillna(0).astype('Int32')
    nowin = pd.isna(ws) | pd.isna(we.values)
    out.loc[nowin, ['inj_count', 'inj_days_out', 'inj_max_days']] = pd.NA
    return out


# ================================================================ 5. transfer-cutoff guard
W = pd.read_csv(os.path.join(BASE, '_seasons_dates_mapping', 'map_season_windows.csv'),
                encoding='utf-8-sig')
W['transfer_history_cutoff'] = pd.to_datetime(W.transfer_history_cutoff)
CUTMAX = W.groupby('year').transfer_history_cutoff.max()
P('\n5. transfer-history cutoff per calendar season: %d seasons, lag %d-%d days after season start'
  % (len(CUTMAX), int((W.transfer_history_cutoff - pd.to_datetime(W.season_start)).dt.days.min()),
     int((W.transfer_history_cutoff - pd.to_datetime(W.season_start)).dt.days.max())))

# ================================================================ 6. build the two objectives
P('\n6. BUILDING market_value AND destination_performance')
STATS = {'league_corrections': 0, 'injury_rows_clipped': 0, 'transfer_slots_guarded': 0,
         'econ_end_guarded': 0, 'econ_start_guarded': 0}
CORRLOG = []

for fam in NEW:
    os.makedirs(os.path.join(DOUT, fam), exist_ok=True)
    for pos in POS:
        for st in ('single', 'multi'):
            src = os.path.join(STG, 'data', fam, '%s_%s.parquet' % (pos, st))
            d = pd.read_parquet(src)
            n0, c0 = d.shape
            nsl = 1 if st == 'single' else 5
            add = BOTH if st == 'single' else BOTH + TMF

            # ---- the season each slot refers to, and the row's prediction cutoff
            if st == 'single':
                seasons = {1: d['season'].values if fam == 'market_value'
                           else d['season_s'].values}
            else:
                seasons = {j: d['slot_s%d' % j].values for j in range(1, nsl + 1)}
            if fam == 'market_value':
                cutoff = pd.to_datetime(d['mv_anchor_season_end']) \
                    if 'mv_anchor_season_end' in d.columns else pd.to_datetime(d['mv_anchor_date'])
            else:
                cutoff = pd.to_datetime(d['transfer_cutoff'])

            # ---- league-scope corrections (destination only)
            ncorr = 0
            if fam == 'destination_performance':
                for side, ccol, scol, clcol, tcol in (
                        ('source', 'comp_s', 'season_s', 'club_s', 'tier_s'),
                        ('dest', 'comp_d', 'season_d', 'club_d', 'tier_d')):
                    bad = ~d[ccol].isin(U)
                    d[ccol + '_raw'] = d[ccol]
                    d[tcol + '_raw'] = d[tcol]
                    if bad.any():
                        cc, ct = club_fix(d.pid[bad].values, d[scol][bad].values,
                                          d[clcol][bad].values)
                        assert pd.Series(cc).isin(U).all(), ('uncorrectable', fam, pos, st, side)
                        d.loc[bad, ccol] = cc
                        d.loc[bad, tcol] = ct
                        ncorr += int(bad.sum())
                        for i, ix in enumerate(d.index[bad]):
                            CORRLOG.append({'objective': fam, 'position': pos, 'setting': st,
                                            'side': side, 'obs_id': d.at[ix, 'obs_id'],
                                            'split': d.at[ix, 'split'],
                                            'season': int(d.at[ix, scol]),
                                            'club': d.at[ix, clcol],
                                            'label_before': d.at[ix, ccol + '_raw'],
                                            'tier_before': d.at[ix, tcol + '_raw'],
                                            'label_after': cc[i], 'tier_after': ct[i]})
                d['league_scope_corrected'] = False
                if ncorr:
                    bs = (~d.comp_s_raw.isin(U)) | (~d.comp_d_raw.isin(U))
                    d.loc[bs, 'league_scope_corrected'] = True
                STATS['league_corrections'] += ncorr

            # ---- attach the enrichment per slot
            for j in range(1, nsl + 1):
                sfx = '' if st == 'single' else '_s%d' % j
                sj = pd.Series(seasons[j])
                idx = pd.MultiIndex.from_arrays([d['pid'], sj.astype('Int64')])
                sub = ENRi.reindex(idx)
                for c in add:
                    d[c + sfx] = sub[c].values

                # destination: recompute injuries over the cutoff-clipped window
                if fam == 'destination_performance':
                    ci = clipped_injuries(d['pid'].values, seasons[j], cutoff)
                    for c in INJ:
                        before = pd.Series(d[c + sfx].values)
                        d[c + sfx] = ci[c].values
                        STATS['injury_rows_clipped'] += int(
                            ((before.fillna(-1).values != ci[c].fillna(-1).values)).sum())

                # authoritative valuations, identical rule in both settings
                vs = VALi.reindex(idx)
                d['mv_season_end_eur' + sfx] = vs.mv_season_end_eur.values
                d['mv_season_start_eur' + sfx] = vs.mv_season_start_eur.values
                d['mv_season_start_source' + sfx] = vs.mv_season_start_source.values

                # TEMPORAL GUARD -- DESTINATION PERFORMANCE ONLY.
                # For classification and market value the prediction cutoff IS the season end and
                # the season-end valuation is the approved season-based baseline, so no guard
                # applies: guarding there on the valuation DATE would reintroduce precisely the
                # valuation-date methodology that was ruled out.
                # For destination performance the cutoff is the transfer, which can fall inside
                # the season, so a valuation resolved after it is genuinely post-transfer.
                if fam == 'destination_performance':
                    ved = pd.to_datetime(vs.v_end_date.values)
                    late_e = pd.notna(ved) & (ved > cutoff.values)
                    if late_e.any():
                        d.loc[late_e, 'mv_season_end_eur' + sfx] = np.nan
                        STATS['econ_end_guarded'] += int(late_e.sum())
                    vsd = pd.to_datetime(vs.v_start_date.values)
                    late_s = pd.notna(vsd) & (vsd > cutoff.values)
                    if late_s.any():
                        d.loc[late_s, 'mv_season_start_eur' + sfx] = np.nan
                        d.loc[late_s, 'mv_season_start_source' + sfx] = np.nan
                        STATS['econ_start_guarded'] += int(late_s.sum())

                # uniform per-row temporal guard on the slot's transfer block
                if st == 'multi':
                    sc = sj.map(CUTMAX)
                    late = (sc.values > cutoff.values)
                    occupied = pd.notna(sj.values)
                    g = late & occupied
                    if g.any():
                        for c in TMF:
                            d.loc[g, c + sfx] = pd.NA if c.endswith(('count',)) else np.nan
                        STATS['transfer_slots_guarded'] += int(g.sum())
                    # structural absence: every enrichment field NULL beyond the depth
                    absent = ~occupied
                    if absent.any():
                        for c in add + ['mv_season_end_eur', 'mv_season_start_eur',
                                        'mv_season_start_source']:
                            d.loc[absent, c + sfx] = np.nan

            f = os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st))
            d = d.loc[:, ~d.columns.duplicated()]
            d.to_parquet(f, index=False, compression='zstd')
            h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
            MAN['datasets'].append({
                'objective': fam, 'position': pos, 'setting': st, 'rows': int(len(d)),
                'players': int(d.pid.nunique()),
                'development': int((d.split == 'development').sum()),
                'test': int((d.split == 'test').sum()),
                'cols_before': int(c0), 'cols_after': int(d.shape[1]),
                'cols_added': int(d.shape[1] - c0), 'league_corrections': ncorr,
                'sha256': h,
                'source_sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest(),
                'origin': 'built_additively_from_frozen',
                'path': 'enriched/data/%s/%s_%s.parquet' % (fam, pos, st)})
            assert len(d) == n0, ('row count changed', fam, pos, st)
            P('   %-24s %-4s %-7s %7d rows  %4d -> %4d cols (+%d)  corrections %d'
              % (fam, pos, st, len(d), c0, d.shape[1], d.shape[1] - c0, ncorr))

P('\n   league-descriptor corrections applied : %d' % STATS['league_corrections'])
P('   transfer slot-observations guarded    : %d' % STATS['transfer_slots_guarded'])
P('   season-end valuations guarded         : %d' % STATS['econ_end_guarded'])
P('   season-start valuations guarded       : %d' % STATS['econ_start_guarded'])

os.makedirs(os.path.join(ROOT, 'manifests'), exist_ok=True)
json.dump(MAN, open(os.path.join(ROOT, 'manifests', 'MANIFEST.json'), 'w', encoding='utf-8'),
          indent=1, default=str)
if CORRLOG:
    pd.DataFrame(CORRLOG).to_csv(os.path.join(ROOT, 'manifests',
                                              'league_scope_corrections_applied.csv'),
                                 index=False, encoding='utf-8-sig')
os.makedirs(os.path.join(ROOT, 'logs'), exist_ok=True)
open(os.path.join(ROOT, 'logs', 'e01_build.log'), 'w', encoding='utf-8').write(
    '\n'.join(LOG) + '\n')
P('\nmanifest, correction log and build log written')
P('datasets in the manifest: %d' % len(MAN['datasets']))
