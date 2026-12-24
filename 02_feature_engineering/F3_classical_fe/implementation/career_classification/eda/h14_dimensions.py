# -*- coding: utf-8 -*-
"""
H14 -- CANDIDATE-VECTOR DIMENSIONS BY POSITION AND VERSION  (reviewer item 7)

Answers three questions exactly:
  14.1  how wide is the candidate vector in each of the 8 cells, separating RETAINED RAW inputs
        from NEWLY ENGINEERED features;
  14.2  does any feature DEFINITION differ between Version A and Version B;
  14.3  what the width becomes under each pos_primary encoding option, since that single choice
        moves the total more than any other.

This is a statement of what approval would commit to. It implements nothing.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, VER, Out, load, metrics, fmt
from _common import SPEC

O = Out('h14_dimensions.txt')
O.head('H14 -- CANDIDATE-VECTOR DIMENSIONS (reviewer item 7)')

CR = pd.read_csv(os.path.join(EV, 'h10_common_rows.csv'), encoding='utf-8-sig')
QQ = pd.read_csv(os.path.join(EV, 'h12_curvature.csv'), encoding='utf-8-sig')
DT = pd.read_csv(os.path.join(EV, 'h13_decision_table.csv'), encoding='utf-8-sig')

NM = ['age', 'minutes', 'matches', 'tier', 'club_tier', 'height', 'foot', 'pos_primary',
      'mv_start_eur', 'mv_end_eur', 'inj_count', 'inj_days_out', 'inj_max_days']

# ---------------------------------------------------------------- 14.1 widths
O.head('14.1 THE CANDIDATE VECTOR, CELL BY CELL')
O('   RAW NUMERIC   approved class-1 predictive inputs that are already numbers, carried')
O('                 unchanged. NONE is dropped: h08 found no exact arithmetic duplication.')
O('   RAW CATEGORICAL  `foot` and `pos_primary`, which are approved inputs but are not numbers')
O('                 and so require an encoding decision before they can enter any vector.')
O('   ENGINEERED    constructions from this pool that are DEFINABLE in that cell.')
O()
ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        pi = set(SPEC['cells']['%s/%s/single' % (ver, pos)]['predictive_inputs'])
        mets = metrics(ver, pos)
        raw_num = len(mets) + len([x for x in NM if x in pi and x not in ('foot', 'pos_primary')])
        n_foot = int(d.foot.nunique(dropna=True))
        n_pp = int(d.pos_primary.nunique(dropna=True)) if 'pos_primary' in pi else 0
        g = CR[(CR.version == ver) & (CR.pos == pos)]
        eng_arith = int(g.candidate.nunique())
        eng_curv = int(QQ[(QQ.version == ver) & (QQ.pos == pos)].metric.nunique())
        eng_vers = 0 if pos == 'GK' else 2            # versatility_n, versatility_groups
        ROWS.append(dict(version=ver, pos=pos, rows=len(d), metrics=len(mets),
                         non_metric_numeric=raw_num - len(mets), raw_numeric=raw_num,
                         foot_levels=n_foot, foot_indicators=max(n_foot - 1, 0),
                         pos_primary_levels=n_pp,
                         pp_full=max(n_pp - 1, 0),
                         pp_coarse=(0 if n_pp == 0 else {'DEF': 1, 'MID': 2, 'FWD': 1}.get(pos, 0)),
                         engineered_arithmetic=eng_arith, engineered_curvature=eng_curv,
                         engineered_versatility=eng_vers,
                         engineered=eng_arith + eng_curv + eng_vers))
W = pd.DataFrame(ROWS)
W['total_pp_full'] = W.raw_numeric + W.foot_indicators + W.pp_full + W.engineered
W['total_pp_coarse'] = W.raw_numeric + W.foot_indicators + W.pp_coarse + W.engineered
W.to_csv(os.path.join(EV, 'h14_dimensions.csv'), index=False, encoding='utf-8-sig')

O('   %-4s %-5s %6s %8s %9s %9s %7s %7s %9s %9s %9s'
  % ('ver', 'pos', 'rows', 'metrics', 'non-met', 'RAW num', 'foot', 'pos_pri', 'ENGIN.',
     'TOTAL(a)', 'TOTAL(b)'))
O('-' * 104)
for r in W.itertuples():
    O('   %-4s %-5s %6d %8d %9d %9d %7d %7d %9d %9d %9d'
      % (r.version.replace('classification_', 'V'), r.pos, r.rows, r.metrics,
         r.non_metric_numeric, r.raw_numeric, r.foot_indicators, r.pp_full, r.engineered,
         r.total_pp_full, r.total_pp_coarse))
O()
O('   TOTAL(a) = with FULL pos_primary indicators (option C2)')
O('   TOTAL(b) = with the COARSENED positional encoding (option C2-alt)')
O()
gk = W[(W.version == 'classification_A') & (W.pos == 'GK')].iloc[0]
nsup = int((load('classification_A', 'GK').final_class == 'Superstar').sum())
O('   READ THE RATIO OF WIDTH TO ROWS. Version A goalkeepers carry %d candidate columns against'
  % int(gk.total_pp_full))
O('   %d observations, of which %d are Superstars. That ratio -- more candidate columns than'
  % (int(gk.rows), nsup))
O('   there are rows in some reckonings, and %.1f columns per Superstar -- is the binding'
  % (gk.total_pp_full / max(nsup, 1)))
O('   constraint on this whole objective. It is also the reason the pool is a POOL: the')
O('   selection stage must reduce it sharply, and this stage\'s job is to hand it something')
O('   worth reducing rather than to pre-empt the reduction.')
O()
O('   WHY THE ENGINEERED COUNT DIFFERS BETWEEN VERSIONS. The arithmetic and interaction')
O('   candidates are IDENTICAL in A and B -- they are properties of the position. The whole')
O('   difference is the CURVATURE family, whose membership is decided by which metric-cells')
O('   retained non-monotone structure after the bias correction, and that is measured against')
O('   the class label, which differs between versions. GK carries %d curvature candidates in A'
  % int(W[(W.version == 'classification_A') & (W.pos == 'GK')].engineered_curvature.iloc[0]))
O('   and %d in B. A FEATURE WHOSE EXISTENCE DEPENDS ON THE LABELLING IS ON WEAKER GROUND THAN'
  % int(W[(W.version == 'classification_B') & (W.pos == 'GK')].engineered_curvature.iloc[0]))
O('   ONE THAT DOES NOT, and the reviewer should weigh family Q accordingly. The alternative --')
O('   taking the union across versions -- is noted but not taken unilaterally.')
O()
for ver in VER:
    g = W[W.version == ver]
    O('   %s: total engineered constructions definable somewhere = %d; vector widths %d-%d'
      % (ver.replace('classification_', 'Version '), int(g.engineered.max()),
         int(g.total_pp_full.min()), int(g.total_pp_full.max())))

# ---------------------------------------------------------------- 14.2 A vs B
O.head('14.2 DOES ANY DEFINITION DIFFER BETWEEN VERSION A AND VERSION B?')
diffs = []
for pos in POS:
    pa = set(SPEC['cells']['classification_A/%s/single' % pos]['predictive_inputs'])
    pb = set(SPEC['cells']['classification_B/%s/single' % pos]['predictive_inputs'])
    if pa != pb:
        diffs.append(('approved inputs', pos, sorted(pa ^ pb)))
    ca = set(CR[(CR.version == 'classification_A') & (CR.pos == pos)].candidate)
    cb = set(CR[(CR.version == 'classification_B') & (CR.pos == pos)].candidate)
    if ca != cb:
        diffs.append(('candidate set', pos, sorted(ca ^ cb)))
    # the template interactions resolve to a cell-specific metric
    for nm in ['X: age x leading metric', 'X: club_tier x leading metric',
               'X: minutes x leading metric']:
        da = CR[(CR.version == 'classification_A') & (CR.pos == pos)
                & (CR.candidate == nm)].definition
        db = CR[(CR.version == 'classification_B') & (CR.pos == pos)
                & (CR.candidate == nm)].definition
        if len(da) and len(db) and da.iloc[0] != db.iloc[0]:
            diffs.append(('TEMPLATE resolves differently', pos,
                          ['A: %s' % da.iloc[0], 'B: %s' % db.iloc[0]]))
O('   approved input sets identical in all 4 positions : %s'
  % ('YES' if not any(k == 'approved inputs' for k, _, _ in diffs) else 'NO'))
O('   candidate sets identical in all 4 positions      : %s'
  % ('YES' if not any(k == 'candidate set' for k, _, _ in diffs) else 'NO'))
O()
tmpl = [d for d in diffs if d[0].startswith('TEMPLATE')]
if tmpl:
    O('   THE ONLY DEFINITIONS THAT DIFFER BETWEEN VERSIONS ARE THE THREE TEMPLATES, whose second')
    O('   factor is "whichever metric leads this cell" and is therefore resolved from the data:')
    for _, pos, vals in tmpl:
        O('     %-5s  %s' % (pos, '   |   '.join(vals)))
    O()
    O('   THIS IS A REAL PROBLEM AND THE REVIEWER SHOULD SEE IT AS ONE. A feature whose')
    O('   definition is chosen by looking at the outcome is not a fixed feature: it is a')
    O('   selection step wearing a feature\'s clothes, and it leaks the development labels into')
    O('   the definition. The three templates are therefore NOT proposed as features. They are')
    O('   proposed as a FORM -- "age interacted with a professional metric" -- for which the')
    O('   reviewer names the metric on football grounds, or which is dropped. Their measured')
    O('   statistics are retained as evidence that the FORM is worth considering.')
else:
    O('   No definition differs between versions.')
O()
O('   Everything else is identical by construction: the metric vocabulary, the approved inputs')
O('   and every arithmetic definition are properties of the POSITION, not of the version. The')
O('   versions differ only in which rows carry which label -- Version A is a subset of Version B')
O('   at 1.0000, and 21.5-40.9 per cent of shared players change class between them.')

# ---------------------------------------------------------------- 14.3 the encoding choice
O.head('14.3 WHAT THE pos_primary CHOICE COSTS')
O('   %-5s %9s %12s %12s %14s %14s'
  % ('pos', 'levels', 'full (K-1)', 'coarsened', 'width (full)', 'width (coarse)'))
O('-' * 104)
for r in W[W.version == 'classification_B'].itertuples():
    O('   %-5s %9d %12d %12d %14d %14d'
      % (r.pos, r.pos_primary_levels, r.pp_full, r.pp_coarse, r.total_pp_full,
         r.total_pp_coarse))
O()
O('   The full encoding adds %d columns across the four positions; the coarsened one adds %d.'
  % (int(W[W.version == 'classification_B'].pp_full.sum()),
     int(W[W.version == 'classification_B'].pp_coarse.sum())))
O('   This is not a free choice at these sample sizes, and h11.3 gives a second reason to prefer')
O('   the coarsened form: the only two established pos_primary levels are LW and LWF, adjacent')
O('   codings of the same football job pointing in opposite directions. A level-by-level')
O('   encoding hard-codes that recording boundary into every model that uses it.')
O()
O('   RECOMMENDATION PUT TO THE REVIEWER, not taken here: C2-alt (coarsened). The reviewer may')
O('   prefer C2 (full) if the selection stage is expected to prune it, or neither.')
O.save()
print('   h14 complete')
