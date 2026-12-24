# -*- coding: utf-8 -*-
"""Column census and proposed candidate counts for all 32 cells, all three objectives.

Read-only.  Run from the repository root:  python -X utf8 -I <this file>
Writes CENSUS.txt and census_by_cell.csv into shared_assessment/.
"""
import os
import re
import pandas as pd

BASE = os.path.abspath('.')
FE = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering')
STG = os.path.join(FE, 'stage_01_data_construction')
OUT = os.path.join(FE, 'shared_assessment')
POS = ['GK', 'DEF', 'MID', 'FWD']
FAM = ['classification_A', 'classification_B', 'market_value', 'destination_performance']
SLOTRE = re.compile(r'^(.*)_s([1-5])$')

L = []
def P(s=''):
    L.append(s)

# approved metric sets, taken from classification (the approved reference)
MET = {}
for pos in POS:
    c = list(pd.read_parquet(os.path.join(STG, 'data', 'classification_A',
                                          '%s_single.parquet' % pos)).columns)
    MET[pos] = set(x[6:] for x in c if x.startswith('avail_'))

P('METRIC SETS -- are the approved sets preserved in every objective?')
P('')
for pos in POS:
    line = '  %-4s approved %3d' % (pos, len(MET[pos]))
    for fam in FAM:
        c = list(pd.read_parquet(os.path.join(STG, 'data', fam,
                                              '%s_single.parquet' % pos)).columns)
        av = set(x[6:] for x in c if x.startswith('avail_') and not x.startswith('avail_y_'))
        line += ' | %s %s' % (fam.split('_')[0][:4], 'EXACT' if av == MET[pos] else 'DIFFERS')
    P(line)
P('')
P('  Targets are drawn FROM the approved set, so no objective carries extra metrics:')
for pos in POS:
    c = list(pd.read_parquet(os.path.join(STG, 'data', 'destination_performance',
                                          '%s_single.parquet' % pos)).columns)
    y = set(x[2:] for x in c if x.startswith('y_'))
    P('    %-4s %2d targets, all inside the approved metric set: %s'
      % (pos, len(y), y <= MET[pos]))
P('')
P('=' * 100)
P('')

# ---------------------------------------------------------------- proposed candidate sets
NON_METRIC = {
    'classification_A': ['age', 'height', 'foot', 'minutes', 'matches', 'tier',
                         'mv_start_eur', 'mv_end_eur', 'inj_count', 'inj_days_out',
                         'inj_max_days'],
    'classification_B': ['age', 'height', 'foot', 'minutes', 'matches', 'tier',
                         'mv_start_eur', 'mv_end_eur', 'inj_count', 'inj_days_out',
                         'inj_max_days'],
    'market_value': ['age', 'height', 'foot', 'minutes', 'matches', 'tier',
                     'mv_start_eur_anchor', 'mv_anchor_eur', 'inj_count', 'inj_days_out',
                     'inj_max_days'],
    'destination_performance': ['age', 'height', 'foot', 'minutes', 'matches', 'tier',
                                'mv_start_eur', 'mv_pre_transfer_eur', 'inj_count',
                                'inj_days_out', 'inj_max_days'],
}
SLOTTED = ['age', 'minutes', 'matches', 'tier', 'mv_start_eur', 'mv_end_eur',
           'inj_count', 'inj_days_out', 'inj_max_days']
STATIC = ['height', 'foot']
TMF = ['tm_prior_move_count', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
       'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date']

P('PROPOSED RAW CANDIDATE INPUT COUNTS  (identical rule in all four families)')
P('')
P('  single = metrics + 11 non-metric + pos_primary (DEF/MID/FWD only)')
P('  multi  = 2 static (height, foot) + depth x (metrics + 9 slotted + pos_primary + 6 transfer)')
P('')
P('  %-6s %-10s %8s %8s %8s %8s' % ('pos', 'metrics', 'single', 'depth2', 'depth3', 'depth5'))
cand = {}
for pos in POS:
    m = len(MET[pos])
    p = 0 if pos == 'GK' else 1
    single = m + 11 + p
    multi = {D: 2 + D * (m + 9 + p + 6) for D in (2, 3, 5)}
    cand[pos] = (single, multi)
    P('  %-6s %-10d %8d %8d %8d %8d'
      % (pos, m, single, multi[2], multi[3], multi[5]))
P('')
P('  Destination performance adds NO contextual inputs: the destination league, club and tier are')
P('  preserved as raw information, not designated as approved predictive inputs.')
P('')
P('=' * 100)
P('')

# ---------------------------------------------------------------- full schema census
P('COMPLETE DATASET SCHEMA vs RAW CANDIDATE INPUT COUNT, all 32 cells')
P('')
P('  %-24s %-5s %-8s %9s %9s %9s %9s %9s'
  % ('objective', 'pos', 'setting', 'rows', 'dev', 'schema', 'candidate', 'targets'))
recs = []
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            # classification reads the ENRICHED layer (the approved built one); the other two
            # still read the frozen layer, since their enrichment is not yet built.
            enr = os.path.join(STG, 'enriched_v1_career_classification', 'data', fam,
                               '%s_%s.parquet' % (pos, st))
            f = enr if os.path.exists(enr) else os.path.join(
                STG, 'data', fam, '%s_%s.parquet' % (pos, st))
            cols = list(pd.read_parquet(f).columns)
            d = pd.read_parquet(f, columns=['split'])
            ntgt = len([c for c in cols if c.startswith('y_')])
            if fam.startswith('classification'):
                ntgt = len([c for c in cols if c in ('y', 'label', 'target')]) or 1
            single, multi = cand[pos]
            nc = single if st == 'single' else multi[5]
            P('  %-24s %-5s %-8s %9s %9s %9d %9d %9d'
              % (fam, pos, st, format(len(d), ',d'),
                 format(int((d.split == 'development').sum()), ',d'),
                 len(cols), nc, ntgt))
            recs.append({'objective': fam, 'position': pos, 'setting': st,
                         'rows': len(d),
                         'development': int((d.split == 'development').sum()),
                         'test': int((d.split == 'test').sum()),
                         'schema_columns': len(cols),
                         'proposed_candidate_inputs': nc,
                         'targets': ntgt,
                         'approved_metrics': len(MET[pos]),
                         'layer': 'enriched' if os.path.exists(enr) else 'frozen'})
P('')
P('  "candidate" is the depth-5 count for multi; depths 2 and 3 are in the table above.')
P('')
pd.DataFrame(recs).to_csv(os.path.join(OUT, 'census_by_cell.csv'),
                          index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- splits preserved
P('=' * 100)
P('')
P('PLAYER-GROUPED SPLITS -- is any player in both development and test?')
P('')
for fam in FAM:
    for st in ('single', 'multi'):
        over = 0
        tot = 0
        for pos in POS:
            d = pd.read_parquet(os.path.join(STG, 'data', fam, '%s_%s.parquet' % (pos, st)),
                                columns=['split', 'pid'])
            dv = set(d.pid[d.split == 'development'])
            te = set(d.pid[d.split == 'test'])
            over += len(dv & te)
            tot += d.pid.nunique()
        P('  %-24s %-8s players %7s   in BOTH splits: %d'
          % (fam, st, format(tot, ',d'), over))
P('')

open(os.path.join(OUT, 'CENSUS.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
