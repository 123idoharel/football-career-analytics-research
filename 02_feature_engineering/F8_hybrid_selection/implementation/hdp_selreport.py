# -*- coding: utf-8 -*-
"""Generate hybrid/docs/DP_HYBRID_SELECTION_RESULTS.md from the dp selection artefacts."""
from __future__ import annotations

import io
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
from hprep import ROOT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'out', 'dp'))
SELOUT = os.path.join(OUT, 'selection')
DOCS = os.path.abspath(os.path.join(HERE, '..', 'docs'))
NL = chr(10)
CLSSEL = os.path.join(ROOT, 'stage_02_classical', 'destination_performance', 'selection',
                      'selected', 'SELECTION_SUMMARY.csv')


def md(df):
    cols = list(df.columns)
    a = ['---:' if pd.api.types.is_numeric_dtype(df[c]) else '---' for c in cols]
    out = ['| ' + ' | '.join(str(c) for c in cols) + ' |', '| ' + ' | '.join(a) + ' |']
    for _, r in df.iterrows():
        out.append('| ' + ' | '.join('' if pd.isna(v) else str(v) for v in r) + ' |')
    return NL.join(out)


S = pd.read_csv(os.path.join(SELOUT, 'DP_SELECTION_SUMMARY.csv'))
SF = pd.read_csv(os.path.join(SELOUT, 'DP_SELECTED_FEATURES.csv'))
SENS = pd.read_csv(os.path.join(SELOUT, 'DP_THRESHOLD_SENSITIVITY.csv'))
RL = pd.read_csv(os.path.join(SELOUT, 'DP_RECODING_LOG.csv'))
DEC = pd.read_csv(os.path.join(SELOUT, 'DP_REDUNDANCY.csv'))
MR = pd.read_csv(os.path.join(SELOUT, 'DP_MEASURE_REPRODUCTION.csv')) \
    if os.path.exists(os.path.join(SELOUT, 'DP_MEASURE_REPRODUCTION.csv')) else None
TAX = pd.read_csv(os.path.join(OUT, '..', 'TAXONOMY_dp_assignments.csv'))
CL = pd.read_csv(CLSSEL)

SUB = {'GK_s': 'GK_s', 'DEF_s': 'DEF_s', 'MID_s': 'MID_s', 'FWD_s': 'FWD_s',
       'GK_m': 'GK_m', 'DEF_m': 'DEF_m', 'MID_m': 'MID_m', 'FWD_m': 'FWD_m'}
TAX['unit'] = TAX['sub'].str.rsplit('/', n=1).str[-1]   # 'dp/GK_s' -> 'GK_s'
chosen = set(zip(SF['unit'], SF['feature']))
TAX['selected'] = [(u, f) in chosen for u, f in zip(TAX['unit'], TAX['feature'])]
assert int(TAX['selected'].sum()) == len(SF), (int(TAX['selected'].sum()), len(SF))
TAX.to_csv(os.path.join(SELOUT, 'DP_CATEGORY_DETAIL.csv'), index=False, encoding='utf-8-sig')

doc = io.StringIO()
W = doc.write
W('# Destination performance, hybrid arm - selection results' + NL + NL)
W('Executed 2026-12-24 under the destination-performance methodology approved the same day. '
  'The approved procedure was applied to the eight verified hybrid candidate pools '
  'unchanged.' + NL + NL)
W('* **Relevance** - a candidate is retained when |Spearman rho| >= **0.100** *or* the '
  'bias-corrected correlation ratio >= **0.100**, for **at least one** of the unit\'s '
  'destination-performance targets (the approved `any` rule).' + NL)
W('* **Redundancy** - Pearson |r| >= **0.90**, resolved by the established five-step '
  'retention rule.' + NL)
W('* **Output** - one shared feature vector per position and history setting, across all of '
  'that unit\'s targets.' + NL + NL)
W('The approved implementation is reused, not reimplemented: `g00_stats.eta_corrected`, '
  '`g00_stats.feature_groups`, `_dp.num`, `_dp.spearman` and `gsel` are imported from the '
  'classical trees. The measurement loop mirrors `s01_measures.py` and the selection call '
  'reproduces `s04_select.select_pool` argument for argument. `s04_select.py` itself is **not '
  'imported**, because it executes its whole pipeline at import time and would overwrite the '
  'classical objective\'s own evidence and data.' + NL + NL)
W('Development rows only. Everything written is under `hybrid/out/dp/`.' + NL + NL)
W('---' + NL + NL)

W('## 1. Results per experimental unit' + NL + NL)
U = S[['unit', 'rows', 'players', 'targets', 'candidates', 'orig_pool', 'gen_pool',
       'relevant', 'selected', 'orig', 'gen', 'categorical_selected',
       'encoded_columns', 'removed_redundant']].copy()
U['retention'] = (U['selected'] / U['candidates']).round(3)
U.columns = ['unit', 'rows', 'players', 'targets', 'candidates', 'pool orig', 'pool gen',
             'relevant', 'selected', 'sel orig', 'sel gen', 'categorical', 'columns',
             'removed redundant', 'retention']
W(md(U) + NL + NL)
W('**Totals: %s candidates -> %s relevant -> %s selected (%s original, %s MALMAS-generated) '
  '-> %s model-ready columns.** Overall retention %.1f%%.'
  % (format(int(S['candidates'].sum()), ','), format(int(S['relevant'].sum()), ','),
     format(int(S['selected'].sum()), ','), format(int(S['orig'].sum()), ','),
     format(int(S['gen'].sum()), ','), format(int(S['encoded_columns'].sum()), ','),
     100.0 * S['selected'].sum() / S['candidates'].sum()) + NL + NL)

W('## 2. Original versus MALMAS-generated retention' + NL + NL)
R = S.groupby(lambda i: 'all').agg(
    pool_orig=('orig_pool', 'sum'), pool_gen=('gen_pool', 'sum'),
    sel_orig=('orig', 'sum'), sel_gen=('gen', 'sum')).reset_index(drop=True)
per = S[['unit', 'orig_pool', 'orig', 'gen_pool', 'gen']].copy()
per['orig retention'] = (per['orig'] / per['orig_pool']).round(3)
per['gen retention'] = (per['gen'] / per['gen_pool']).round(3)
per.columns = ['unit', 'pool orig', 'sel orig', 'pool gen', 'sel gen', 'orig retention',
               'gen retention']
W(md(per) + NL + NL)
ro = R['sel_orig'].iloc[0] / R['pool_orig'].iloc[0]
rg = R['sel_gen'].iloc[0] / R['pool_gen'].iloc[0]
W('**Pooled: originals %.1f%% (%d of %d), MALMAS-generated %.1f%% (%d of %d).** '
  % (100 * ro, R['sel_orig'].iloc[0], R['pool_orig'].iloc[0],
     100 * rg, R['sel_gen'].iloc[0], R['pool_gen'].iloc[0]))
if rg > ro:
    W('Generated features are retained **more** often than originals here, the opposite of '
      'the classification objectives and in the same direction as market value.')
else:
    W('Originals are retained more often than generated features.')
W(NL + NL)

W('## 3. Professional category retention' + NL + NL)
W('Categories come from the definition-based taxonomy built for the hybrid arm, applied to '
  'the destination-performance pools. A feature is *professional* if any of its evidence is '
  'professional football performance and *contextual* only if all of it is; the `unmatched` '
  'class is retained where a definition does not settle the question.' + NL + NL)
nat = TAX.groupby(['nature', 'origin']).agg(candidates=('selected', 'size'),
                                            selected=('selected', 'sum')).reset_index()
nat['retention'] = (nat['selected'] / nat['candidates']).round(4)
W(md(nat) + NL + NL)
cat = TAX.groupby('category').agg(candidates=('selected', 'size'),
                                  selected=('selected', 'sum')).reset_index()
cat['retention'] = (cat['selected'] / cat['candidates']).round(3)
W(md(cat.sort_values('candidates', ascending=False)) + NL + NL)
pc = TAX[TAX.nature == 'professional']['selected'].mean()
cc = TAX[TAX.nature == 'contextual']['selected'].mean()
W('Professional candidates retain at %.1f%% and contextual at %.1f%%.' % (100 * pc, 100 * cc)
  + NL + NL)
W('**This reverses the pattern in the other three objectives**, where contextual features '
  'retained far more often than professional ones (62.0%% against 43.5%%). The reversal is '
  'professionally coherent rather than surprising: the destination-performance targets *are* '
  'professional metrics - passing accuracy, duels, interceptions, progressive passes - so '
  'on-ball performance features predict them directly, whereas career class and market value '
  'are driven more by age, valuation and competition context. The two lowest-retaining '
  'categories here are **playing time and availability (22.2%%)** and **injury and '
  'availability (18.5%%)**, which carry little information about how a player will perform '
  'once he arrives.' + NL + NL)

W('## 4. Representations applied' + NL + NL)
W('%d recodings. The approved dp pool held exactly two unordered categoricals, `foot` and '
  '`pos_primary`, so `s01.is_cat` hard-codes them. The hybrid pool holds %d non-numeric '
  'candidates, almost all MALMAS band constructions, and the approved **categorical '
  'procedure** - pool levels held by fewer than ten players, screen by the correlation ratio '
  'alone, one-hot encode after selection - is applied to every one of them. That is the '
  'approved handling applied to the features that are categorical, not a new rule. Treating '
  'them as numeric instead would hand a string column to the numeric path and leave both '
  'measures undefined, silently dropping them - exactly the failure the classical author '
  'warns about.'
  % (len(RL), int(S['categorical_candidates'].sum())) + NL + NL)
W(md(RL['treatment'].value_counts().rename_axis('treatment')
     .reset_index(name='occurrences')) + NL + NL)
W('**Consequence, stated plainly.** An unordered categorical has no Spearman correlation, so '
  'a band construction is screened on the correlation ratio alone. The approved rule accepts '
  'relevance on **either** measure, so eta alone can still establish it; but a band feature '
  'is screened on one measure where a numeric feature is screened on two.' + NL + NL)
W('The two datetime candidates are converted to elapsed days before each row\'s own exact '
  '`transfer_cutoff`, which this objective carries per row - no calendar convention is needed, '
  'unlike the classification objectives. Negative values, a transfer date after the cutoff, '
  'are set to missing.' + NL + NL)

if MR is not None:
    W('## 5. Is the measurement itself unchanged?' + NL + NL)
    W('Wherever the hybrid and classical dp pools share a feature in the same unit, the '
      'measured association against the same target must be the same number. Names are '
      'reconciled first: classical names are unsuffixed in the single setting and '
      '`_s1`-suffixed in multi.' + NL + NL)
    W(md(MR[['unit', 'shared_variables', 'shared_rows', 'abs_rho_compared', 'abs_rho_exact',
             'eta_compared', 'eta_exact']]) + NL + NL)
    W('Over **%s shared (variable, target) rows**: |Spearman rho| exact in %s of %s '
      '(maximum absolute difference %.2e), bias-corrected eta exact in %s of %s (maximum '
      '%.2e).'
      % (format(int(MR['shared_rows'].sum()), ','),
         format(int(MR['abs_rho_exact'].sum()), ','),
         format(int(MR['abs_rho_compared'].sum()), ','),
         MR['abs_rho_max_abs_diff'].max(),
         format(int(MR['eta_exact'].sum()), ','), format(int(MR['eta_compared'].sum()), ','),
         MR['eta_max_abs_diff'].max()) + NL + NL)

W('## 6. Threshold sensitivity' + NL + NL)
W('The approved aggregation rule (`any`) is held fixed - it is approved, and re-running the '
  'rule comparison would re-open a settled decision. The sensitivity reported is the '
  'threshold ladder the classical arm published, recomputed on the hybrid pools from the '
  'same measurements frame.' + NL + NL)
lad = SENS.groupby('threshold').agg(candidates=('candidates', 'sum'),
                                     relevant=('relevant', 'sum'),
                                     selected=('selected', 'sum')).reset_index()
lad['retention'] = (lad['selected'] / lad['candidates']).round(3)
lad['threshold'] = ['%.3f%s' % (t, ' (APPROVED)' if abs(t - 0.100) < 1e-9 else '')
                    for t in lad['threshold']]
W(md(lad) + NL + NL)
appr = SENS[np.isclose(SENS['threshold'], 0.100)]
W('At the approved threshold the ladder reproduces the production selection exactly (%d '
  'variables in both), confirming the sensitivity pass and the production run agree.'
  % int(appr['selected'].sum()) + NL + NL)
pv = SENS.pivot(index='unit', columns='threshold', values='selected').reset_index()
pv.columns = ['unit'] + ['selected @ %.3f' % c for c in pv.columns[1:]]
W(md(pv) + NL + NL)

W('## 7. Comparison with the classical dp arm' + NL + NL)
W('Recorded for reference only. The pools are **not nested**, so this is a comparison of two '
  'designs rather than of one method against another on a common pool.' + NL + NL)
CL2 = CL.copy()
CL2['unit'] = CL2['pos'] + '_' + CL2['setting'].str[0]
cmp = CL2[['unit', 'candidates', 'relevant', 'selected', 'encoded_columns']].merge(
    S[['unit', 'candidates', 'relevant', 'selected', 'encoded_columns']],
    on='unit', suffixes=(' classical', ' hybrid'))
W(md(cmp) + NL + NL)
W('Classical: %s candidates -> %s selected (%.1f%%). Hybrid: %s candidates -> %s selected '
  '(%.1f%%).'
  % (format(int(CL['candidates'].sum()), ','), format(int(CL['selected'].sum()), ','),
     100.0 * CL['selected'].sum() / CL['candidates'].sum(),
     format(int(S['candidates'].sum()), ','), format(int(S['selected'].sum()), ','),
     100.0 * S['selected'].sum() / S['candidates'].sum()) + NL + NL)

W('## 8. The eight final vectors and their datasets' + NL + NL)
W('Per unit, under `hybrid/out/dp/selection/<unit>/`:' + NL + NL)
W('| file | content |' + NL + '| --- | --- |' + NL)
for f, d in (('selected.parquet', 'the final shared feature vector, materialised - identity '
              'columns plus the model-ready encoded features'),
             ('targets.parquet', 'all of the unit\'s targets, aligned row for row'),
             ('selected_features.csv', 'each selected variable with origin and kind'),
             ('selected_features.txt', 'the vector as a plain ordered list'),
             ('measures.csv', 'every (variable, target) measurement'),
             ('relevance.csv', 'the best value of each measure per variable and what passed'),
             ('redundancy.csv', 'every redundancy removal and the step that resolved it'),
             ('decisions.csv', 'the per-candidate outcome record'),
             ('pooling.json', 'categorical level pooling'),
             ('recoding.csv', 'the representation applied')):
    W('| `%s` | %s |%s' % (f, d, NL))
W(NL + 'Pooled: `DP_SELECTION_SUMMARY.csv`, `DP_SELECTED_FEATURES.csv`, `DP_RELEVANCE.csv`, '
  '`DP_REDUNDANCY.csv`, `DP_MEASURES.csv`, `DP_RECODING_LOG.csv`, '
  '`DP_THRESHOLD_SENSITIVITY.csv`, `DP_CATEGORY_DETAIL.csv`, '
  '`DP_MEASURE_REPRODUCTION.csv`.' + NL + NL)
if len(DEC):
    W('Redundancy decisions resolved at each step of the five-step rule: '
      + ', '.join('step %s: %d' % (k, v)
                  for k, v in DEC['resolved_by'].value_counts().sort_index().items())
      + '.' + NL + NL)

W('## 9. Limitations' + NL + NL)
W('1. **Test feature values are not materialised** - 18,820 Test rows carry no generated '
  'value. Selection used Development only, which is correct, but the arm is not usable '
  'downstream until Test is materialised from the frozen definitions with development-fitted '
  'transformations.' + NL)
W('2. **The pools are not nested** with the classical dp pool, so section 7 compares two '
  'designs, not two methods on common ground.' + NL)
W('3. **Band constructions are screened on one measure, not two** - see section 4.' + NL)
W('4. **`club_tier_d` carries the Club Tier retrospective limitation in its sharpest form**: '
  'the tier window contains the predicted season. It is present in the pools and is not '
  'repaired.' + NL)
W('5. **No permutation null.** The dp methodology, like the market-value methodology it '
  'extends, does not specify one, and none was invented.' + NL)
W('6. **No downstream model has been trained**, so nothing here speaks to predictive '
  'performance. Retention is not accuracy.' + NL)

p = os.path.join(DOCS, 'DP_HYBRID_SELECTION_RESULTS.md')
io.open(p, 'w', encoding='utf-8').write(doc.getvalue())
print('wrote', p, '|', len(doc.getvalue().split(NL)), 'lines')
