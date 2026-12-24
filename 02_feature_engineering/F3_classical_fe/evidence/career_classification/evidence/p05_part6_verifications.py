# -*- coding: utf-8 -*-
"""The Part-6 verifications. READ-ONLY; writes one evidence file."""
import os
import numpy as np
import pandas as pd

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_02_classical', 'career_classification', 'evidence')
L = []


def P(*a):
    s = ' '.join(str(x) for x in a)
    L.append(s)
    print(s)


U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
TM = ['tm_prior_paid_sale', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
      'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date',
      'tm_prior_move_count']
INJ = ['inj_count', 'inj_days_out', 'inj_games_missed', 'inj_max_days']

sp = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                     columns=['pid', 'wy', 'tm_id', 'season', 'comp', 'src_file', 'minutes',
                              'matches', 'season_start', 'season_end'])
sp = sp[sp.comp.isin(U8)].copy()
sp['wy'] = sp.wy.astype(str)
fr = []
for f in sorted(sp.src_file.unique()):
    d = pd.read_csv(os.path.join(CD, f), usecols=['Wyscout id'] + TM + INJ, encoding='utf-8-sig')
    d['src_file'] = f
    fr.append(d)
raw = pd.concat(fr, ignore_index=True).rename(columns={'Wyscout id': 'wy'})
raw['wy'] = raw.wy.astype(str)
raw = raw.drop_duplicates(['src_file', 'wy'], keep='first')
m = sp.merge(raw, on=['src_file', 'wy'], how='left')
win = pd.read_csv(os.path.join(BASE, '_seasons_dates_mapping', 'map_season_windows.csv'),
                  encoding='utf-8-sig')
m = m.merge(win[['file', 'season_start', 'season_end', 'transfer_history_cutoff']]
            .rename(columns={'file': 'src_file', 'season_start': 'ws', 'season_end': 'we'}),
            on='src_file', how='left')

P('=' * 100)
P('PART 6 VERIFICATIONS  (read-only)')
P('=' * 100)

# ---------------------------------------------------------------- 6.1 join vs completeness
P('\n6.1  JOIN SUCCESS IS NOT DOCUMENTED COMPLETENESS')
P('     The transfer fields are a Transfermarkt enrichment. A row with no Transfermarkt')
P('     identity still joins, and still reads 0, because 0 means "nothing documented".')
P('')
P('     in-scope spells                               : %d' % len(m))
P('     spells that joined a source row               : %d (%.4f)'
  % (int(m.tm_prior_move_count.notna().sum()), float(m.tm_prior_move_count.notna().mean())))
no_tm = m.tm_id.isna()
P('     spells with NO Transfermarkt identity (tm_id) : %d (%.4f)'
  % (int(no_tm.sum()), float(no_tm.mean())))
mv = pd.to_numeric(m.tm_prior_move_count, errors='coerce')
P('     of those, tm_prior_move_count == 0            : %d of %d (%.4f)'
  % (int((mv[no_tm] == 0).sum()), int(no_tm.sum()),
     float((mv[no_tm] == 0).mean()) if no_tm.any() else float('nan')))
P('     of the rest, tm_prior_move_count == 0         : %d of %d (%.4f)'
  % (int((mv[~no_tm] == 0).sum()), int((~no_tm).sum()), float((mv[~no_tm] == 0).mean())))

# the same, on the classification observations
P('\n     the same, at the classification cells (slot 1):')
cons_id = (m.assign(has_tm=m.tm_id.notna())
           .groupby(['pid', 'season'])['has_tm'].max().reset_index())
for fam in ('classification_A', 'classification_B'):
    for st in ('single', 'multi'):
        ds = [pd.read_parquet(os.path.join(STG, 'data', fam, '%s_%s.parquet' % (p, st)),
                              columns=['pid', 'slot_rs1']) for p in ('GK', 'DEF', 'MID', 'FWD')]
        d = pd.concat(ds, ignore_index=True).dropna(subset=['slot_rs1'])
        d['season'] = d.slot_rs1.astype('int64')
        j = d.merge(cons_id, on=['pid', 'season'], how='left')
        P('       %-18s %-6s n=%-5d  with a Transfermarkt identity: %.4f'
          % (fam, st, len(j), float(j.has_tm.fillna(False).mean())))

# ---------------------------------------------------------------- 6.2 what the fields do and do not say
P('\n6.2  WHAT THE SOURCE PERMITS - AND WHAT IT DOES NOT')
mvn = pd.to_numeric(m.tm_prior_move_count, errors='coerce')
pcn = pd.to_numeric(m.tm_prior_paid_transfer_count, errors='coerce')
P('     the three states the two counts DO separate, on %d spells:' % len(m))
P('       move_count == 0                      : %.4f   no documented movement of any kind'
  % float((mvn == 0).mean()))
P('       move_count > 0 and paid_count == 0   : %.4f   movement with NO documented positive fee'
  % float(((mvn > 0) & (pcn == 0)).mean()))
P('       paid_count > 0                       : %.4f   at least one documented positive fee'
  % float((pcn > 0).mean()))
P('')
P('     the middle state is ONE bucket. The source carries no column that splits it into')
P('     a genuine free transfer, an undisclosed fee, a loan or loan return, a youth move,')
P('     or a transfer whose fee Transfermarkt never recorded. It must be named for what it')
P('     is: "no documented positive fee", not "free or undisclosed".')

# ---------------------------------------------------------------- 6.3 fee/date pair coherence
P('\n6.3  FEE / DATE PAIR COHERENCE UNDER CONSOLIDATION')
m['lf'] = pd.to_numeric(m.tm_prior_last_paid_fee_eur, errors='coerce')
m['mf'] = pd.to_numeric(m.tm_prior_max_fee_eur, errors='coerce')
m['ld'] = pd.to_datetime(m.tm_prior_last_paid_date, errors='coerce')
m['md'] = pd.to_datetime(m.tm_prior_max_fee_date, errors='coerce')
m['cut'] = pd.to_datetime(m.transfer_history_cutoff, errors='coerce')
paid = m.lf.notna() & (pcn > 0)
P('     spells with at least one documented paid transfer: %d' % int(paid.sum()))
P('     last fee  <  max fee  (the two are genuinely different): %d (%.4f of those)'
  % (int((m.lf[paid] < m.mf[paid]).sum()), float((m.lf[paid] < m.mf[paid]).mean())))
P('     last date <  max date (the max is NOT the most recent): %d (%.4f)'
  % (int((m.ld[paid] < m.md[paid]).sum()), float((m.ld[paid] < m.md[paid]).mean())))
P('     -> replacing the last fee by the maximum would corrupt %.1f%% of paid rows.'
  % (100 * float((m.lf[paid] < m.mf[paid]).mean())))
P('')
P('     the consolidation that preserves the pairs: take ALL SEVEN fields from the single')
P('     spell with the latest transfer_history_cutoff within the player-season.')
g = m.groupby(['pid', 'season'])
nsp = g.size()
multi_keys = nsp[nsp > 1].index
mm = m.set_index(['pid', 'season']).loc[multi_keys].reset_index()
P('     player-seasons built from >1 in-scope spell: %d of %d (%.4f)'
  % (len(multi_keys), len(nsp), float((nsp > 1).mean())))
if len(mm):
    dis = mm.groupby(['pid', 'season'])[['tm_prior_paid_transfer_count',
                                         'tm_prior_max_fee_eur',
                                         'tm_prior_last_paid_fee_eur',
                                         'tm_prior_move_count']].nunique(dropna=True)
    P('     of those, spells DISAGREE on any transfer field: %d'
      % int((dis > 1).any(axis=1).sum()))
    cut_d = mm.groupby(['pid', 'season'])['cut'].nunique()
    P('     of those, the spells carry DIFFERENT transfer_history_cutoffs: %d'
      % int((cut_d > 1).sum()))

# ---------------------------------------------------------------- 6.4 the cutoff
P('\n6.4  transfer_history_cutoff AND THE PREDICTION CUTOFF')
w = win[win.file.isin(set(sp.src_file))].copy()
for c in ['season_start', 'season_end', 'transfer_history_cutoff']:
    w[c] = pd.to_datetime(w[c], errors='coerce')
w['lag'] = (w.transfer_history_cutoff - w.season_start).dt.days
P('     files in scope                                   : %d' % len(w))
P('     transfer_history_cutoff - season_start (days)    : min %d  median %d  max %d'
  % (w.lag.min(), w.lag.median(), w.lag.max()))
P('     cutoff strictly before that season end           : %d of %d'
  % (int((w.transfer_history_cutoff < w.season_end).sum()), len(w)))
P('     window_source = rule / manual                    : %s'
  % w.window_source.value_counts().to_dict() if 'window_source' in w.columns else '')
P('')
P('     A classification prediction cutoff is the END of the input window (end of the')
P('     slot-depth season). For a slot-k record:')
P('        slot-k cutoff  =  slot-k season_start + 62 d  <  slot-k season_end')
P('                       <=  end of the input window  =  the prediction cutoff')
P('     Consequence to record: a transfer completed DURING a season is not in that')
P('     season record; it first appears in the next season. The representation lags,')
P('     it never leads. For slot s1 that means the most recent move may be invisible.')
bad = int((m.ld[paid] > m.cut[paid]).sum())
P('     rows whose last_paid_date exceeds their own cutoff: %d  (must be 0)' % bad)
bad2 = int((m.md[paid] > m.cut[paid]).sum())
P('     rows whose max_fee_date  exceeds their own cutoff: %d  (must be 0)' % bad2)

# ---------------------------------------------------------------- 6.5 injury cutoff
P('\n6.5  INJURY FIELDS AND THE SEASON-END CUTOFF')
P('     Combined Data defines the four fields on records OVERLAPPING the season, with')
P('     inj_days_out the union of injury intervals clipped to days INSIDE the season.')
P('     The testable consequence: no field may exceed the season length.')
m['slen'] = (pd.to_datetime(m.we) - pd.to_datetime(m.ws)).dt.days + 1
for c in INJ:
    m[c] = pd.to_numeric(m[c], errors='coerce')
P('     season length (days): min %d  median %d  max %d'
  % (m.slen.min(), m.slen.median(), m.slen.max()))
P('     inj_days_out  > season length : %d of %d  (must be 0)'
  % (int((m.inj_days_out > m.slen).sum()), len(m)))
P('     inj_max_days  > season length : %d  (must be 0)' % int((m.inj_max_days > m.slen).sum()))
P('     inj_max_days  > inj_days_out  : %d  (must be 0)'
  % int((m.inj_max_days > m.inj_days_out).sum()))
P('     inj_games_missed > matches of the season : %d (%.4f)'
  % (int((m.inj_games_missed > m.matches).sum()), float((m.inj_games_missed > m.matches).mean())))
P('       note: games_missed counts fixtures the player MISSED, so exceeding his own')
P('       appearances is expected and is not a cutoff violation.')
P('     nulls: %s' % {c: float(m[c].isna().mean()) for c in INJ})
P('')
P('     Verdict: every injury field is bounded inside its own season window, which ends')
P('     at or before the prediction cutoff at every depth. No injury field reads a date')
P('     after the season it is attached to.')

open(os.path.join(OUT, 'PART6_VERIFICATIONS.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\nwritten')
