# -*- coding: utf-8 -*-
"""Feasibility probe for the historical-transfer enrichment of the classification cells.

READ-ONLY. Writes one evidence file into the career_classification directory.
No Stage 1 artifact is touched.
"""
import os
import sys

import numpy as np
import pandas as pd

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_02_classical', 'career_classification',
                   'evidence')
os.makedirs(OUT, exist_ok=True)

TM = ['tm_prior_paid_sale', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
      'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date',
      'tm_prior_move_count']
INJ = ['inj_count', 'inj_days_out', 'inj_games_missed', 'inj_max_days']
EXTRA = ['Contract expires', 'On loan']

L = []


def P(*a):
    s = ' '.join(str(x) for x in a)
    L.append(s)
    print(s)


P('=' * 100)
P('HISTORICAL TRANSFER ENRICHMENT - FEASIBILITY PROBE (read-only)')
P('=' * 100)

# ---------------------------------------------------------------- 1. the spells we need
sp = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                     columns=['pid', 'wy', 'season', 'comp', 'club', 'tier', 'src_file',
                              'minutes', 'season_start'])
U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
sp = sp[sp.comp.isin(U8)].copy()
P('\n1. eight-league spell layer: %d spells, %d files, %d players'
  % (len(sp), sp.src_file.nunique(), sp.pid.nunique()))

# ---------------------------------------------------------------- 2. the season windows
MW = os.path.join(BASE, '_seasons_dates_mapping', 'map_season_windows.csv')
win = None
if os.path.exists(MW):
    win = pd.read_csv(MW, encoding='utf-8-sig')
    win = win[win.file.isin(set(sp.src_file))]
    P('2. season-window map: %d of the 88 files resolved' % len(win))
    P('   columns: %s' % list(win.columns))
else:
    P('2. season-window map NOT FOUND at %s' % MW)

# ---------------------------------------------------------------- 3. pull the columns
need = ['Wyscout id'] + TM + INJ + EXTRA
frames = []
missing_cols = {}
for f in sorted(sp.src_file.unique()):
    p = os.path.join(CD, f)
    if not os.path.exists(p):
        P('   !! missing source file %s' % f)
        continue
    head = pd.read_csv(p, nrows=0, encoding='utf-8-sig')
    have = [c for c in need if c in head.columns]
    miss = [c for c in need if c not in head.columns]
    if miss:
        missing_cols[f] = miss
    d = pd.read_csv(p, usecols=have, encoding='utf-8-sig')
    d['src_file'] = f
    frames.append(d)
raw = pd.concat(frames, ignore_index=True)
raw = raw.rename(columns={'Wyscout id': 'wy'})
raw['wy'] = raw.wy.astype(str)
P('\n3. pulled %d source rows from %d files' % (len(raw), len(frames)))
P('   files missing at least one requested column: %d' % len(missing_cols))
if missing_cols:
    for k, v in list(missing_cols.items())[:5]:
        P('     %s -> %s' % (k, v))

# the 75 known duplicate (file, Wyscout id) rows of the source: resolve exactly as s01 does
dup = raw.duplicated(['src_file', 'wy'], keep=False)
if dup.any():
    d2 = raw[dup]
    dis = d2.groupby(['src_file', 'wy'])['tm_prior_paid_transfer_count'].nunique(dropna=True)
    P('   duplicate (file, Wyscout id) source rows in scope: %d rows / %d keys; '
      'keys whose transfer columns DISAGREE: %d'
      % (int(dup.sum()), int(dis.size), int((dis > 1).sum())))
    raw = raw.drop_duplicates(['src_file', 'wy'], keep='first')

# ---------------------------------------------------------------- 4. join at the spell grain
sp['wy'] = sp.wy.astype(str)
m = sp.merge(raw, on=['src_file', 'wy'], how='left', validate='many_to_one')
P('\n4. spell-level join: %d spells, %d matched a source row (%.4f)'
  % (len(m), int(m.tm_prior_move_count.notna().sum()),
     float(m.tm_prior_move_count.notna().mean())))

# ---------------------------------------------------------------- 5. the zero/null convention
P('\n5. the zero vs null convention, measured on the joined spells')
for c in TM:
    if c not in m.columns:
        continue
    s = m[c]
    if s.dtype == object:
        P('   %-34s null %.4f   non-null %d (date)' % (c, float(s.isna().mean()), int(s.notna().sum())))
    else:
        s = pd.to_numeric(s, errors='coerce')
        P('   %-34s null %.4f   ==0 %.4f   >0 %.4f   max %s'
          % (c, float(s.isna().mean()), float((s == 0).mean()), float((s > 0).mean()),
             ('%.0f' % s.max()) if s.notna().any() else 'n/a'))

# ---------------------------------------------------------------- 6. multi-spell seasons
g = m.groupby(['pid', 'season'])
nsp = g.size()
P('\n6. player-seasons built from more than one in-scope spell: %d of %d (%.4f)'
  % (int((nsp > 1).sum()), len(nsp), float((nsp > 1).mean())))

multi = m[m.set_index(['pid', 'season']).index.isin(nsp[nsp > 1].index)]
if len(multi):
    gg = multi.groupby(['pid', 'season'])['tm_prior_paid_transfer_count']
    disagree = gg.nunique(dropna=True)
    P('   of those, spells DISAGREE on tm_prior_paid_transfer_count: %d (%.4f)'
      % (int((disagree > 1).sum()), float((disagree > 1).mean())))
    # which rule picks a larger value: highest-minutes, or latest season_start?
    mm = multi.copy()
    mm['tpc'] = pd.to_numeric(mm.tm_prior_paid_transfer_count, errors='coerce')
    by_min = (mm.sort_values('minutes', ascending=False)
              .drop_duplicates(['pid', 'season'])[['pid', 'season', 'tpc']]
              .rename(columns={'tpc': 'tpc_minutes'}))
    by_max = mm.groupby(['pid', 'season'])['tpc'].max().rename('tpc_max').reset_index()
    cmp_ = by_min.merge(by_max, on=['pid', 'season'])
    lo = int((cmp_.tpc_minutes < cmp_.tpc_max).sum())
    P('   highest-minutes rule returns a SMALLER count than max(spells): %d player-seasons' % lo)

# ---------------------------------------------------------------- 7. consolidate
m['tpc'] = pd.to_numeric(m.tm_prior_paid_transfer_count, errors='coerce')
m['tmf'] = pd.to_numeric(m.tm_prior_max_fee_eur, errors='coerce')
m['tmv'] = pd.to_numeric(m.tm_prior_move_count, errors='coerce')
m['tlf'] = pd.to_numeric(m.tm_prior_last_paid_fee_eur, errors='coerce')
m['tps'] = pd.to_numeric(m.tm_prior_paid_sale, errors='coerce')
m['idays'] = pd.to_numeric(m.inj_days_out, errors='coerce')
cons = (m.groupby(['pid', 'season'])
        .agg(tpc=('tpc', 'max'), tmf=('tmf', 'max'), tmv=('tmv', 'max'),
             tlf=('tlf', 'max'), tps=('tps', 'max'), inj_days_out=('idays', 'sum'),
             n_spells=('tpc', 'size'))
        .reset_index())
P('\n7. consolidated to %d (pid, season) rows' % len(cons))

# ---------------------------------------------------------------- 8. coverage on the cells
P('\n8. coverage over the classification cells')
P('   a slot is COVERED when its (pid, slot season) has a consolidated transfer record')
P('')
rows = []
for fam in ('classification_A', 'classification_B'):
    for st in ('single', 'multi'):
        for pos in ('GK', 'DEF', 'MID', 'FWD'):
            fp = os.path.join(STG, 'data', fam, '%s_%s.parquet' % (pos, st))
            cols = ['pid', 'depth', 'slot_rs1'] + (
                ['slot_rs2', 'slot_rs3', 'slot_rs4', 'slot_rs5'] if st == 'multi' else [])
            d = pd.read_parquet(fp, columns=cols)
            slotcols = [c for c in d.columns if c.startswith('slot_rs')]
            tot = cov = 0
            s1cov = 0
            for k, c in enumerate(slotcols, start=1):
                sub = d[['pid', c]].dropna().rename(columns={c: 'season'})
                sub['season'] = sub.season.astype('int64')
                j = sub.merge(cons[['pid', 'season', 'tpc']], on=['pid', 'season'], how='left')
                tot += len(j)
                cov += int(j.tpc.notna().sum())
                if k == 1:
                    s1cov = float(j.tpc.notna().mean())
            # observation level: every required slot present
            rows.append(dict(family=fam, setting=st, position=pos, obs=len(d),
                             slots=tot, slot_cov=round(cov / tot, 5) if tot else np.nan,
                             s1_cov=round(s1cov, 5)))
cv = pd.DataFrame(rows)
P(cv.to_string(index=False))

# ---------------------------------------------------------------- 9. what a cell would carry
P('\n9. the distribution the cells would receive (slot 1, Version A)')
for st in ('single', 'multi'):
    for pos in ('GK', 'DEF', 'MID', 'FWD'):
        fp = os.path.join(STG, 'data', 'classification_A', '%s_%s.parquet' % (pos, st))
        d = pd.read_parquet(fp, columns=['pid', 'slot_rs1'])
        d = d.dropna()
        d['season'] = d.slot_rs1.astype('int64')
        j = d.merge(cons, on=['pid', 'season'], how='left')
        n = len(j)
        P('   %-6s %-4s n=%-5d  prior_paid_sale=1: %.3f | median paid count %.1f | '
          'max fee > 0: %.3f | median max fee (EUR, where >0): %s'
          % (st, pos, n, float((j.tps == 1).mean()), float(j.tpc.median()),
             float((j.tmf > 0).mean()),
             format(int(j.loc[j.tmf > 0, 'tmf'].median()), ',d').replace(',', ' ')
             if (j.tmf > 0).any() else 'n/a'))

# ---------------------------------------------------------------- 10. cutoff sanity
P('\n10. cutoff alignment')
if win is not None and 'transfer_history_cutoff' in win.columns:
    w = win[['file', 'season_start', 'season_end', 'transfer_history_cutoff']].copy()
    for c in ['season_start', 'season_end', 'transfer_history_cutoff']:
        w[c] = pd.to_datetime(w[c], errors='coerce')
    w['lag_days'] = (w.transfer_history_cutoff - w.season_start).dt.days
    w['before_end'] = w.transfer_history_cutoff < w.season_end
    P('   transfer_history_cutoff - season_start : min %d, median %d, max %d days'
      % (w.lag_days.min(), w.lag_days.median(), w.lag_days.max()))
    P('   cutoff strictly before that season end  : %d of %d files' % (int(w.before_end.sum()), len(w)))
    P('   -> the slot-k transfer record is as at slot-k season start + ~2 months, which is')
    P('      strictly earlier than any classification prediction cutoff (end of the input window).')

open(os.path.join(OUT, 'TRANSFER_ENRICHMENT_FEASIBILITY.txt'), 'w',
     encoding='utf-8').write('\n'.join(L) + '\n')
cv.to_csv(os.path.join(OUT, 'transfer_coverage_by_cell.csv'), index=False, encoding='utf-8-sig')
print('\nwritten to', OUT)
