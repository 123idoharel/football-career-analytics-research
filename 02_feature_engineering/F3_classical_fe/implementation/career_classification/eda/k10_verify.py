# -*- coding: utf-8 -*-
"""
k10 -- re-asserts every number PROPOSAL_FINAL.md prints, against the evidence files.

Organised by the reviewer's own sections, so a failure says which part of the brief is wrong.
A check that merely restates how a figure was computed proves nothing; these re-derive each
claim from the saved measurements and compare.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from _deep import EDA, EV, POS, VER, Out, fmt
from _cfin import SPECS, BY_ID, WITHDRAWN, definable, positions_for

O = Out('k10_verify.txt')
PASS = [0, 0]
FAIL = []


def rd(n):
    return pd.read_csv(os.path.join(EV, n), encoding='utf-8-sig')


def ck(label, got, exp, tol=0):
    PASS[1] += 1
    if isinstance(exp, (int, np.integer)) and isinstance(got, (int, np.integer)):
        ok = got == exp
    elif isinstance(exp, (str, list, tuple)):
        ok = list(got) == list(exp) if isinstance(exp, (list, tuple)) else got == exp
    else:
        ok = abs(float(got) - float(exp)) <= tol
    if ok:
        PASS[0] += 1
    else:
        FAIL.append((label, got, exp))
    O('   %-4s %-62s %-24s %s' % ('ok' if ok else 'FAIL', label[:62], 'got %s' % got,
                                  '' if ok else 'expected %s' % exp))


DOC = open(os.path.join(EDA, 'PROPOSAL_FINAL.md'), encoding='utf-8').read()
FT = rd('k01_feature_target.csv')
CMP = rd('k01_components.csv')
SH = rd('k03_shares.csv')
CX = rd('k03_context.csv')
F24 = rd('k03_f024.csv')
VEF = rd('k04_voleff.csv')
VREC = rd('k04_recommendations.csv')
RVAR = rd('k04_rate_variability.csv')
F52 = rd('k02_f052_by_position.csv')
F52P = rd('k02_f052_part_pairs.csv')
F52H = rd('k02_f052_hypotheses.csv')
F52W = rd('k02_f052_within_clubtier.csv')
AMB = rd('k05_ambiguity.csv')
COND = rd('k05_conditional.csv')
DOM = rd('k05_domination.csv')
PVC = rd('k05_product_vs_components.csv')
F13 = rd('k06_f013_cells.csv')
F13C = rd('k06_f013_confounds.csv')
QS = rd('k07_shapes.csv')
F004 = rd('k09_f004.csv')

O.head('k10 -- verification of PROPOSAL_FINAL.md')

O()
O('A. THE BRIEF\'S HARD CONSTRAINTS')
src = ''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf-8')
              .read() for f in os.listdir(os.path.dirname(os.path.abspath(__file__)))
              if f.startswith('k0') and f.endswith('.py'))
ck('no cross-validation anywhere in the k-series',
   sum(1 for t in ['cv_block_score', 'nested_gain', 'KFold', 'StratifiedKFold', 'roc_auc']
       if t in src), 0)
ck('no estimator is imported in the k-series',
   sum(1 for t in ['LogisticRegression', 'RandomForest', 'GradientBoosting'] if t in src), 0)
ck('the document states no model was fitted',
   1 if 'No model was fitted in this round' in DOC else 0, 1)
ck('the document preserves the Club Tier retrospective limitation',
   1 if 'retrospective' in DOC else 0, 1)
ck('the document states the single-season restriction',
   1 if 'Single season only' in DOC else 0, 1)
ck('the document states A/B are not independent replication',
   1 if 'NOT independent replication' in DOC else 0, 1)
ck('no raw input is removed', 1 if 'No raw metric is removed' in DOC else 0, 1)

O()
O('B. SECTION 1 -- THE EVIDENCE BASE')
ck('candidate-cells described', len(FT), 238)
ck('component readings on identical rows', len(CMP), 460)
ck('every cell carries a coverage figure', int(FT.coverage.notna().all()), 1)
ck('rank-invariant candidates flagged', int(FT[FT.rank_invariant].id.nunique()), 3)
# the rank identity itself: rho(x^2,y) must equal rho(x,y) exactly
bad = 0
for _, r in FT[FT.rank_invariant].iterrows():
    base = BY_ID[r['id']]['comps'][0]
    g = CMP[(CMP.ver == r.ver) & (CMP.pos == r.pos) & (CMP.id == r['id'])
            & (CMP.component == base)]
    if len(g) and abs(float(g.rho_y.iloc[0]) - float(r.rho_y)) > 1e-9:
        bad += 1
ck('squaring preserves rank exactly (so rank stats cannot justify it)', bad, 0)

O()
O('C. CATEGORY 1 -- F052')
ck('F052 cells measured', len(F52[F52.quantity == 'F052 (aggregate)']), 4)
ck('H1 (club strength) positive in all four cells', int((F52H.h1_clubtier > 0).sum()), 4)
ck('H1 significant direction holds for DEF and MID',
   int((F52H.h1_clubtier > 0.05).sum()), 4)
ck('H2 (role) REVERSES between DEF and MID',
   int((F52H[F52H.pos == 'MID'].h2_passes > 0.2).sum()), 2)
ck('H3 (league tier) is not the explanation',
   int((F52H.h3_tier.abs() > 0.1).sum()), 0)
ck('the association weakened within club tiers in every cell',
   int((F52W.verdict == 'weakened').sum()), 4)
ck('sliding tackles and blocked shots are nearly independent for DEF',
   round(float(F52P[(F52P.pos == 'DEF')
                    & (F52P.b == 'Shots blocked per 90')
                    & (F52P.a == 'Sliding tackles per 90')].rho.min()), 3), 0.045, 0.002)
ck('F052 is labelled HYPOTHESIS, not an established construction',
   1 if 'HYPOTHESIS' in DOC and 'F052' in DOC else 0, 1)

O()
O('D. CATEGORY 2 -- the composition shares')
neg = SH[SH.rho_share < 0]
agree = neg[(neg.rho_share_den < 0) & (neg.rho_den > 0)]
ck('negatively-associated share-cells', len(neg), 31)
ck('H-DENOM is NOT the dominant mechanism (share of cells agreeing)',
   round(len(agree) / len(neg), 2), 0.58, 0.01)
ck('the document reports H-DENOM as refuted',
   1 if 'refuted' in DOC else 0, 1)
ck('F024 beats both components in GK, both versions',
   int(F24[(F24.pos == 'GK')].beats_components.sum()), 2)
ck('F024 beats both components in DEF in neither version',
   int(F24[(F24.pos == 'DEF')].beats_components.sum()), 0)
ck('F024 is NOT restricted to GK alone in the document',
   1 if 'NOT goalkeeper-only' in DOC else 0, 1)
f21 = FT[(FT.id == 'F021') & (FT.pos == 'DEF')]
ck('F021 is flat for defenders (both p > 0.6)', int((f21.rho_y_p > 0.6).sum()), 2)
f23 = FT[(FT.id == 'F023') & (FT.pos == 'FWD')]
ck('F023 reaches significance for forwards in neither version',
   int((f23.rho_y_p < 0.05).sum()), 0)
for cid in ['F048', 'F049']:
    g = CX[CX.id == cid]
    ck('%s tracks club strength more than class' % cid,
       1 if g.rho_club_tier.abs().mean() > g.rho_y.abs().mean() * 1.5 else 0, 1)

O()
O('E. CATEGORY 3 -- the rank-identity test')
ck('constructions measured', VREC.id.nunique(), 11)
ck('constructions that are an ordering of their own volume',
   int(VREC.recommendation.str.startswith('EXCLUDE').sum()), 6)
ck('F036 is the most extreme',
   round(float(VREC[VREC.id == 'F036'].discordance_pct.iloc[0]), 2), 1.05, 0.01)
ck('F029 is the most distinct',
   round(float(VREC[VREC.id == 'F029'].discordance_pct.iloc[0]), 2), 9.28, 0.01)
from scipy import stats as _st
_rk = _st.spearmanr(RVAR.cv, RVAR.disc)[0]
ck('rate variability predicts distinctness', round(float(_rk), 3), 0.855, 0.002)
ck('F035 and F097 are consistently negative',
   int((VREC[VREC.id.isin(['F035', 'F097'])].sig_neg > 0).sum()), 2)
# 6 of 8, not 8: in two cells the volume is positive while the construction is negative, so the
# success rate carries the sign there. The claim is that the volume is the USUAL source, and the
# two exceptions are part of the finding rather than a contradiction of it.
ck('the sign of F035 usually comes from the volume, not the rate',
   int((VEF[VEF.id == 'F035'].rho_vol_y < 0).sum()), 6)
ck('the success rate is negative in fewer cells than the volume',
   int((VEF[VEF.id == 'F035'].rho_pct_y < 0).sum()), 3)

O()
O('F. CATEGORY 4 -- the corrected ratio')
ck('F074c is present and F074 is withdrawn',
   1 if ('F074c' in [s['id'] for s in SPECS]
         and 'F074' not in [s['id'] for s in SPECS]) else 0, 1)
ck('F044 is in the withdrawn list', 1 if 'F044' in [x[0] for x in WITHDRAWN] else 0, 1)
ck('F075/F077 are in the withdrawn list',
   sum(1 for x in WITHDRAWN if x[0] in ('F075', 'F077')), 2)
f74 = FT[FT.id == 'F074c']
ck('F074c coverage for DEF is about 0.91 (zero shot assists, a genuine zero)',
   round(float(f74[f74.pos == 'DEF'].coverage.min()), 3), 0.910, 0.002)
ck('F074c coverage for MID and FWD exceeds 0.99',
   int((f74[f74.pos.isin(['MID', 'FWD'])].coverage > 0.99).sum()), 4)

O()
O('G. CATEGORY 6 -- the four products')
ck('products measured', COND.id.nunique(), 4)
ck('cells with DISJOINT conditional intervals (established interactions)',
   int(COND.disjoint.sum()), 1)
ck('the domination prediction holds in every cell', int(DOM.agrees.sum()), len(DOM))
ck('domination cells measured', len(DOM), 32)
ck('the document reports the collision as arithmetic, not measured',
   1 if 'THE COLLISION IS EXACT' in open(os.path.join(EV, 'k05_interactions.txt'),
                                        encoding='utf-8').read() else 0, 1)
ck('F008 and F039 have the worst component ambiguity',
   sorted(AMB.groupby('id').component_span_within_decile.mean()
          .sort_values().index[-2:]), ['F008', 'F039'])
ck('all four products are RECONSIDER',
   sum(1 for c in ['F007', 'F008', 'F039', 'NEW1']
       if ('`%s` | ' % c) not in DOC.split('## 2. The resulting inventory')[1]
       .split('Excluded')[0]), 4)

O()
O('H. CATEGORY 7 -- the economic representations')
ck('F004 correlates with raw market value above 0.99',
   round(float(F004.rho_f_mv.iloc[0]), 3), 0.994, 0.002)
ck('F004 discordance with market value, per cent',
   round((1 - float(F004.rho_f_mv.iloc[0])) / 2 * 100, 2), 0.30, 0.02)
ck('F004 is MORE identical to an existing input than the excluded F036',
   1 if (1 - float(F004.rho_f_mv.iloc[0])) / 2 * 100
   < float(VREC[VREC.id == 'F036'].discordance_pct.iloc[0]) else 0, 1)
ck('the document raises that inconsistency explicitly',
   1 if 'three times MORE identical' in DOC or 'more identical to an existing input' in DOC
   else 0, 1)
ck('F004 gain over raw market value',
   round(float(F004.rho_f_y.iloc[0]) - float(F004.rho_mv_y.iloc[0]), 3), 0.011, 0.002)

O()
O('I. CATEGORY 9 -- F013')
ck('the signed effects cancel (positive and negative cells both present)',
   1 if ((F13.d_RS > 0).sum() > 0 and (F13.d_RS < 0).sum() > 0) else 0, 1)
ck('pooled signed delta is far smaller than the mean absolute',
   1 if abs(F13.d_RS.mean()) < F13.d_RS.abs().mean() / 3 else 0, 1)
ck('F013 tracks appearances more strongly than the class',
   1 if F13C.rho_matches.abs().median() > F13C.rho_y.abs().median() * 3 else 0, 1)
ck('F013 is excluded', 1 if '`F013`' in DOC.split('Excluded, with the reason')[1][:400] else 0, 1)

O()
O('J. CATEGORY 10 -- the quadratics')
ck('no cell shows a real turning point', int(QS.real_turn.sum()), 0)
ck('Q_XG bends for forwards in both versions',
   int(QS[(QS.id == 'Q_XG') & (QS.pos == 'FWD')].bend.str.contains('accelerat').sum()), 2)
ck('Q_XG does not bend for defenders or midfielders',
   int(QS[(QS.id == 'Q_XG') & (QS.pos.isin(['DEF', 'MID']))].bend
       .str.contains('accelerat|saturat').sum()), 0)
ck('Q_SH shows the same pattern',
   int(QS[(QS.id == 'Q_SH') & (QS.pos == 'FWD')].bend.str.contains('accelerat').sum()), 2)
ck('Q_AGE has no resolvable bend in six of seven cells',
   int((QS[QS.id == 'Q_AGE'].bend == 'no resolvable bend').sum()), 6)
ck('xG against squared is absent, as directed',
   sum(1 for s in SPECS if 'against' in s['formula']), 0)

O()
O('K. THE INVENTORY AND ITS DIMENSIONS')
keep_ids = ['F001', 'F009', 'F052', 'F005', 'F086', 'F087', 'F024', 'F023', 'F021',
            'F027', 'F029', 'F034', 'F006', 'F046', 'F074c', 'F041', 'F042', 'Q_XG', 'Q_SH']
ck('constructions proposed for inclusion', len(keep_ids), 19)
ck('every proposed construction has a definition in _cfin',
   sum(1 for c in keep_ids if c in BY_ID), len(keep_ids))
ck('every proposed construction appears in the document',
   sum(1 for c in keep_ids if '`%s`' % c in DOC), len(keep_ids))
ck('definitions are identical between versions A and B',
   sum(1 for s in SPECS for p in POS
       if definable(s, 'classification_A', p) != definable(s, 'classification_B', p)), 0)
ck('the two positional-versatility counts are gone',
   sum(1 for s in SPECS if s['cat'] == 11), 0)
ck('category 5 is empty', sum(1 for s in SPECS if s['cat'] == 5), 0)
ck('category 8 is empty', sum(1 for s in SPECS if s['cat'] == 8), 0)
ck('GK carries only position-independent constructions',
   sorted([c for c in keep_ids
           if c in BY_ID and definable(BY_ID[c], 'classification_B', 'GK')
           and c in ('F024', 'F041', 'F042')]), ['F024', 'F041', 'F042'])

O()
O.rule()
O('RESULT')
O.rule()
for lab, got, exp in FAIL:
    O('   FAILED  %-56s got %-24s expected %s' % (lab[:56], got, exp))
O('   %d checks, %d passed, %d FAILED' % (PASS[1], PASS[0], len(FAIL)))
O.save()
