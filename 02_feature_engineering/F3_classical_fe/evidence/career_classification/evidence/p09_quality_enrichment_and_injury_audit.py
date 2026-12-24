# -*- coding: utf-8 -*-
"""Quality review - enrichment fields, the three reconsidered fields, the injury audit."""
import os
import ast
import numpy as np
import pandas as pd

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
VTI = os.path.join(BASE, 'Values_Transfers_Injuries')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering',
                   'stage_02_classical', 'career_classification', 'evidence')
L = []


def P(*a):
    s = ' '.join(str(x) for x in a)
    L.append(s)
    print(s)


U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
POS = ['GK', 'DEF', 'MID', 'FWD']
FAM = ['classification_A', 'classification_B']
TM = ['tm_prior_paid_sale', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
      'tm_prior_last_paid_fee_eur', 'tm_prior_move_count']
INJ = ['inj_count', 'inj_days_out', 'inj_games_missed', 'inj_max_days']

# ------------------------------------------------------------------ spell layer
sp = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                     columns=['pid', 'wy', 'tm_id', 'season', 'comp', 'club', 'src_file',
                              'minutes', 'matches', 'pos_primary', 'pos_list'])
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
m = m.merge(win[['file', 'season_start', 'season_end']]
            .rename(columns={'file': 'src_file', 'season_start': 'ws', 'season_end': 'we'}),
            on='src_file', how='left')

# consolidated player-season view (the enrichment as specified)
m['has_tm'] = m.tm_id.notna()
inj_s = m.groupby(['pid', 'season'])[INJ].sum().reset_index()
pos_s = (m.sort_values('minutes', ascending=False).drop_duplicates(['pid', 'season'])
         [['pid', 'season', 'pos_primary', 'pos_list', 'club', 'comp']])
tm_s = (m.sort_values('minutes', ascending=False).drop_duplicates(['pid', 'season'])
        [['pid', 'season', 'has_tm'] + TM])
cons = inj_s.merge(pos_s, on=['pid', 'season']).merge(tm_s, on=['pid', 'season'])


def cell(fam, pos, st, extra):
    d = pd.read_parquet(os.path.join(STG, 'data', fam, '%s_%s.parquet' % (pos, st)),
                        columns=['pid', 'split'] + extra)
    return d[d.split == 'development'].copy()


P('=' * 104)
P('PART B - ENRICHMENT FIELDS, THE RECONSIDERED FIELDS, AND THE INJURY AUDIT')
P('=' * 104)

# ===================================================================== B.1 positional
P('\nB.1  POSITIONAL INFORMATION - pos_primary AND pos_list')
P('     measured on the consolidated player-season layer restricted to the development cells.')
P('')
P('     %-14s %7s %9s %9s %9s %9s' % ('cell', 'n', 'prim nn', 'list nn', 'prim uq', 'list uq'))
for fam in FAM:
    for pos in POS:
        d = cell(fam, pos, 'single', ['slot_rs1'])
        d['season'] = d.slot_rs1.astype('int64')
        j = d.merge(cons, on=['pid', 'season'], how='left')
        P('     %-14s %7d %9.4f %9.4f %9d %9d'
          % ('%s/%s' % (fam[-1], pos), len(j), j.pos_primary.notna().mean(),
             j.pos_list.notna().mean(), j.pos_primary.nunique(), j.pos_list.nunique()))

P('\n     Does pos_list add information beyond pos_primary?  (all in-scope player-seasons)')
pl = cons.pos_list.fillna('').astype(str)
pp = cons.pos_primary.fillna('').astype(str)
n_el = pl.apply(lambda s: 0 if not s else len([x for x in s.split(',') if x.strip()]))
P('       player-seasons                                  : %d' % len(cons))
P('       pos_list distinct values                        : %d' % cons.pos_list.nunique())
P('       pos_primary distinct values                     : %d' % cons.pos_primary.nunique())
P('       number of positions listed: ==1 %.4f | ==2 %.4f | >=3 %.4f'
  % ((n_el == 1).mean(), (n_el == 2).mean(), (n_el >= 3).mean()))
first = pl.apply(lambda s: s.split(',')[0].strip() if s else '')
P('       pos_primary == first element of pos_list        : %.4f' % (pp == first).mean())
P('       pos_primary appears anywhere in pos_list        : %.4f'
  % np.mean([a in b for a, b in zip(pp, pl)]))
P('       pos_list == pos_primary exactly (adds nothing)  : %.4f' % (pl.str.strip() == pp).mean())

# ===================================================================== B.2 injuries
P('\nB.2  INJURY FIELDS - DOCUMENTED ABSENCE versus ABSENT SOURCE INFORMATION')
P('     Combined Data writes 0, never null, when nothing is documented. The accepted')
P('     meaning on record is "no documented injury information for this player-season",')
P('     NOT proven absence of injury.')
P('')
allz = (cons[INJ].fillna(0).sum(axis=1) == 0)
P('     in-scope player-seasons                          : %d' % len(cons))
P('     all four fields zero                             : %d (%.4f)' % (int(allz.sum()), allz.mean()))
P('     of those, the player has NO Transfermarkt identity: %d (%.4f of the all-zero rows)'
  % (int((allz & ~cons.has_tm).sum()),
     float((~cons.has_tm[allz]).mean())))
P('     of the rows with >=1 documented injury            : %d (%.4f)'
  % (int((~allz).sum()), float((~allz).mean())))
P('')
P('     -> a zero therefore means one of two different things, and the two are')
P('        separable only by the Transfermarkt identity, which is NOT a predictive field.')
P('')
for fam in FAM:
    for pos in POS:
        d = cell(fam, pos, 'single', ['slot_rs1'])
        d['season'] = d.slot_rs1.astype('int64')
        j = d.merge(cons, on=['pid', 'season'], how='left')
        z = (j[INJ].fillna(0).sum(axis=1) == 0)
        P('     %-14s single  n=%-5d  all-zero injury %.4f   >=1 documented %.4f'
          % ('%s/%s' % (fam[-1], pos), len(j), z.mean(), (~z).mean()))

# ===================================================================== B.3 the audit
P('\nB.3  inj_games_missed - SOURCE CALCULATION AUDIT  (the Part 4 question)')
P('     Documented rule (SOURCES_MERGE_PLAN.md 4.4):')
P('         prorated_games   = games_missed x overlap_days / full_injury_days')
P('         full_injury_days = (until - from) + 1')
P('         inj_games_missed = round( sum over groups of max(prorated within group) )')
P('')
P('     Both the numerator `games_missed` and the denominator `full_injury_days` are')
P('     properties of the WHOLE injury spell. For an injury still unresolved at the')
P('     season end, `until` lies in the future and `games_missed` counts fixtures played')
P('     AFTER the prediction cutoff. The pro-rating scales a post-cutoff total; it does')
P('     not remove the post-cutoff information.')
P('')
inj = pd.read_csv(os.path.join(VTI, 'injuries.csv'), encoding='utf-8-sig',
                  usecols=['wyscout_id', 'transfermarkt_id', 'from', 'until',
                           'days_out', 'games_missed'])
inj['wy'] = inj.wyscout_id.astype('Int64').astype(str)
inj['f'] = pd.to_datetime(inj['from'], format='%d/%m/%Y', errors='coerce')
inj['u'] = pd.to_datetime(inj['until'], format='%d/%m/%Y', errors='coerce')
inj = inj.dropna(subset=['f', 'u'])
P('     dated injury records in the source               : %d' % len(inj))
sw = m[['wy', 'season', 'ws', 'we']].drop_duplicates()
sw['ws'] = pd.to_datetime(sw.ws)
sw['we'] = pd.to_datetime(sw.we)
jj = sw.merge(inj[['wy', 'f', 'u', 'days_out', 'games_missed']], on='wy', how='inner')
ov = (jj.f <= jj.we) & (jj.u >= jj.ws)
jj = jj[ov].copy()
P('     records overlapping an in-scope league-season    : %d' % len(jj))
past = jj.u > jj.we
P('     of those, the injury ENDS AFTER that season end  : %d (%.4f)'
  % (int(past.sum()), float(past.mean())))
P('       i.e. `until`, `days_out` and `games_missed` for these records were not')
P('       knowable at the season-end prediction cutoff.')
jj['full'] = (jj.u - jj.f).dt.days + 1
jj['ovl'] = ((jj[['u', 'we']].min(axis=1) - jj[['f', 'ws']].max(axis=1)).dt.days + 1)
P('     among the records that end after the season end:')
P('       median full injury length (days)               : %.0f' % jj.full[past].median())
P('       median days of it INSIDE the season            : %.0f' % jj.ovl[past].median())
P('       median source games_missed (whole spell)       : %.0f'
  % pd.to_numeric(jj.games_missed[past], errors='coerce').median())
P('       records whose span crosses into a LATER season : %d' % int(past.sum()))
P('')
affected = (jj[past].groupby(['wy', 'season']).size().reset_index()[['wy', 'season']])
affected['hit'] = True
cm = m[['pid', 'wy', 'season']].drop_duplicates().merge(affected, on=['wy', 'season'], how='left')
cm['hit'] = cm.hit.fillna(False)
ps_hit = cm.groupby(['pid', 'season'])['hit'].max().reset_index()
c2 = cons.merge(ps_hit, on=['pid', 'season'], how='left')
c2['hit'] = c2.hit.fillna(False)
nz = c2.inj_games_missed.fillna(0) > 0
P('     player-seasons with inj_games_missed > 0         : %d' % int(nz.sum()))
P('     of those, at least one contributing record ends after the season end: %d (%.4f)'
  % (int((nz & c2.hit).sum()), float(c2.hit[nz].mean())))
P('     share of ALL in-scope player-seasons so affected : %.4f' % float((nz & c2.hit).mean()))
P('')
P('     The same test for the other three fields:')
P('       inj_count    counts records OVERLAPPING the season. A record overlaps once it')
P('                    has begun, so membership is decided by `from` alone. SAFE.')
P('       inj_days_out is the union of intervals CLIPPED to days inside the season, so an')
P('                    unresolved injury contributes only its observed days. SAFE.')
P('       inj_max_days is the largest single-record CLIPPED overlap. SAFE.')
P('       inj_games_missed is the only one of the four that reads the resolved end of the')
P('                    injury. NOT SAFE.')
for fam in FAM:
    d = pd.concat([cell(fam, p, 'single', ['slot_rs1']) for p in POS], ignore_index=True)
    d['season'] = d.slot_rs1.astype('int64')
    j = d.merge(c2[['pid', 'season', 'inj_games_missed', 'hit']], on=['pid', 'season'], how='left')
    n = j.inj_games_missed.fillna(0) > 0
    P('     %-18s single development: games_missed>0 on %d rows; contaminated %d (%.4f of them)'
      % (fam, int(n.sum()), int((n & j.hit.fillna(False)).sum()),
         float(j.hit.fillna(False)[n].mean()) if n.any() else 0.0))

# ===================================================================== B.4 transfer
P('\nB.4  HISTORICAL TRANSFER FIELDS - per occupied slot, development multi cells')
P('     "documented" = tm_prior_move_count > 0. "paid" = tm_prior_paid_transfer_count > 0.')
P('')
for fam in FAM:
    for pos in POS:
        cols = ['depth'] + ['slot_rs%d' % k for k in range(1, 6)]
        d = cell(fam, pos, 'multi', cols)
        for k in range(1, 6):
            occ = d[d.depth >= k].copy()
            if not len(occ):
                continue
            occ['season'] = occ['slot_rs%d' % k].astype('Int64')
            j = occ.merge(cons, on=['pid', 'season'], how='left')
            mv = pd.to_numeric(j.tm_prior_move_count, errors='coerce')
            pc = pd.to_numeric(j.tm_prior_paid_transfer_count, errors='coerce')
            lf = pd.to_numeric(j.tm_prior_last_paid_fee_eur, errors='coerce')
            P('     %-14s s%d n=%-5d  joined %.4f  has_tm %.4f  documented %.4f  paid %.4f  fee>0 %.4f'
              % ('%s/%s' % (fam[-1], pos), k, len(j), mv.notna().mean(),
                 j.has_tm.fillna(False).mean(), (mv > 0).mean(), (pc > 0).mean(), (lf > 0).mean()))

# ===================================================================== B.5 context
P('\nB.5  COMPETITIVE AND CLUB CONTEXT - cardinality on the development cells')
P('     %-14s %7s %8s %8s' % ('cell', 'n', 'comp uq', 'club uq'))
for fam in FAM:
    for pos in POS:
        d = cell(fam, pos, 'single', ['slot_rs1'])
        d['season'] = d.slot_rs1.astype('int64')
        j = d.merge(cons, on=['pid', 'season'], how='left')
        P('     %-14s %7d %8d %8d' % ('%s/%s' % (fam[-1], pos), len(j),
                                      j.comp.nunique(), j.club.nunique()))

open(os.path.join(OUT, '_partB.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n--- PART B written ---')
