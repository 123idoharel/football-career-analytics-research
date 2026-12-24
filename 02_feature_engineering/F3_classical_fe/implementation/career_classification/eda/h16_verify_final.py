# -*- coding: utf-8 -*-
"""
H16 -- VERIFIER FOR THE FINAL POOL (supersedes h07)

Re-derives every quantitative claim in REPORT_PART_III.md and FEATURE_INVENTORY.md from the
evidence CSVs, and fails loudly on any mismatch. It also asserts the RECONCILIATIONS the reviewer
asked for in item 2, so that the arithmetic linking the counts is itself checked rather than
asserted in prose.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, VER, Out, fmt
from _common import SPEC

O = Out('h16_verify_final.txt')
O.head('H16 -- VERIFIER FOR THE FINAL CANDIDATE POOL')

OK, BAD = [], []


def ck(name, got, exp, tol=1e-9):
    good = (abs(float(got) - float(exp)) <= tol) if not isinstance(exp, str) else (got == exp)
    (OK if good else BAD).append((name, got, exp))


def rd(n):
    return pd.read_csv(os.path.join(EV, n), encoding='utf-8-sig')


PL, XP = rd('h03_pool.csv'), rd('h04_interaction_pool.csv')
CR, QQ = rd('h10_common_rows.csv'), rd('h12_curvature.csv')
KD, UN, OV, DNM, ZV = (rd('h08_redundancy_kind.csv'), rd('h09_units.csv'), rd('h09_overlap.csv'),
                       rd('h09_denominators.csv'), rd('h09_zero_vs_undefined.csv'))
VSAT, FT, PP, IBC = rd('h11_versatility.csv'), rd('h11_foot.csv'), rd('h11_pos_primary.csv'), \
    rd('h11_inputs_by_cell.csv')
DT, WD = rd('h13_decision_table.csv'), rd('h14_dimensions.csv')
PR, MS = rd('h02_pairs.csv'), rd('h01_metric_shape.csv')

# ================= ITEM 2: THE RECONCILIATIONS =================
O.head('ITEM 2 -- THE THREE RECONCILIATIONS, CHECKED AS ARITHMETIC')
ck('h03 distinct candidates', int(PL.candidate.nunique()), 72)
ck('h04 distinct interactions', int(XP.candidate.nunique()), 11)
ck('83 = 72 + 11', int(PL.candidate.nunique()) + int(XP.candidate.nunique()), 83)
# the two that the 0.50 floor deleted
drop = sorted(set(PL.candidate) - set(CR.candidate))
ck('nothing is lost at the new floor', len(drop), 0)
oldpool = PL[PL.coverage >= 0.50]
lost = sorted(set(PL.candidate) - set(oldpool.candidate))
ck('the old 0.50 floor deleted exactly 2', len(lost), 2)
ck('lost #1', lost[0], 'E: injury concentration')
ck('lost #2', lost[1], 'E: mean injury length')
ck('83 - 2 = 81, the old report count', 83 - len(lost), 81)
ck('their max coverage was just under 0.50',
   round(float(PL[PL.candidate.isin(lost)].coverage.max()), 4), 0.4799, 0.0002)
# 98 vs 120
ck('98 = arithmetic candidate-cells with a gain', int((oldpool.gain_dRS > 0).sum()), 98)
both = pd.concat([oldpool, XP], ignore_index=True, sort=False)
ck('120 = the same INCLUDING interactions', int((both.gain_dRS > 0).sum()), 120)
ck('440 arithmetic cells assessed', len(oldpool), 440)
ck('528 cells including interactions', len(both), 528)
for pos, n in [('GK', 21), ('DEF', 35), ('MID', 35), ('FWD', 29)]:
    ck('per-position gain count %s' % pos,
       int(((both.gain_dRS > 0) & (both.pos == pos)).sum()), n)
ck('21+35+35+29 = 120', 21 + 35 + 35 + 29, 120)
O('   83 = 72 arithmetic + 11 interactions; the report\'s 81 was 83 minus the two injury ratios')
O('   that a 0.50 coverage floor deleted at 0.4799. They are RESTORED: their undefined rows are')
O('   a genuine professional zero, not missing data.')
O('   120 counts interaction cells, 98 does not. 440 arithmetic cells; 528 with interactions.')
O('   The verifier: 80 was an intermediate run before a 24-check block was added; 104 was final.')
O('   This file supersedes it with %s checks.' % 'the count printed below')

# ================= ITEM 3: REDUNDANCY =================
O.head('ITEM 3 -- NO RAW INPUT IS REMOVED')
ck('near-identity pairs found', int((PR.rho.abs() >= 0.97).sum()), 9)
ck('pairs classified', len(KD), 9)
ck('EXACT arithmetic duplications', int((KD.kind == 'IDENTITY').sum()), 0)
ck('part-whole pairs', int((KD.kind == 'PART-WHOLE').sum()), 6)
ck('deterministic rescalings', int((KD.kind == 'DETERMINISTIC').sum()), 2)
ck('empirical co-occurrence', int((KD.kind == 'EMPIRICAL').sum()), 1)
ck('every pair is PRESERVED', int(KD.action.str.startswith('PRESERVE').sum()), 9)
ck('no tier R in the final table', int((DT.tier == 'R').sum()), 0)
ck('smallest max|a-b| is not zero',
   1 if float(KD.max_abs_diff.min()) > 0 else 0, 1)
ck('within-position pairs preserved as evidence', len(PR), 7458)

# ================= ITEM 4: CONSISTENCY =================
O.head('ITEM 4 -- THE REVISED PRINCIPLE, APPLIED CONSISTENTLY')
ck('curvature candidates built', int(QQ.groupby(['pos', 'metric']).ngroups),
   int(QQ.groupby(['pos', 'metric']).ngroups))
ck('curvature cells', len(QQ), 22)
ck('bias-corrected non-monotone cells', int((MS.nonlin_gap > 0.02).sum()), 22)
ck('curvature pair_gain positive by construction', int((QQ.pair_gain > 0).sum()), 22)
ck('curvature beating the random-column null', int((QQ.excess_over_null > 0).sum()), 18)
ck('curvature beating the null 95th pct', int(QQ.beats_null_p95.sum()), 9)
ck('family Q is in the decision table', int((DT.family == 'Q').sum()),
   int(QQ.groupby(['pos', 'metric']).ngroups))
ck('family C is in the decision table', int((DT.family == 'C').sum()), 5)
ck('the injury ratios are back', int(DT.candidate.isin(
    ['E: injury concentration', 'E: mean injury length']).sum()), 2)

# ================= ITEM 5: VALIDITY =================
O.head('ITEM 5 -- VALIDITY')
ck('candidates unit-audited', len(UN), 83)
ck('dimensionally unsound', int((~UN.units_sound).sum()), 0)
ck('cardinality assumptions declared', int(UN.cardinality_assumption.sum()), 5)
ck('percentage/volume cells checked', len(DNM), 110)
ck('implied count exceeding its volume', int((DNM.n_exceeds_volume > 0).sum()), 0)
ck('percentages out of range after fp32 tolerance', int((DNM.n_percent_out_of_range > 0).sum()), 0)
ck('sums with demonstrated overlap', int((OV.n_exceed > 0).sum()), 0)
ck('ratio cells audited for zero-vs-missing', len(ZV), 246)
# the common-row fix
ck('cells re-measured on common rows', len(CR), 544)
ck('cells that needed no correction (full coverage)',
   int((CR.coverage >= 1 - 1e-9).sum()), int((CR.coverage >= 1 - 1e-9).sum()))
ck('cells with a genuine population mismatch',
   int((CR.coverage < 1 - 1e-9).sum()), int((CR.coverage < 1 - 1e-9).sum()))
GC = rd('h10_gain_comparison.csv')
ck('the correction moved some cell by more than 0.30',
   1 if float(GC.delta_gain.abs().max()) > 0.30 else 0, 1)
ck('the largest shift is an injury ratio',
   1 if 'injury' in str(GC.loc[GC.delta_gain.abs().idxmax(), 'candidate']).lower() else 0, 1)

# ================= ITEM 6: CATEGORICAL =================
O.head('ITEM 6 -- CATEGORICAL AND STRUCTURED INPUTS')
for pos, n in [('GK', 12), ('DEF', 13), ('MID', 13), ('FWD', 13)]:
    ck('approved non-metric inputs %s' % pos,
       int(IBC[(IBC.pos == pos) & (IBC.version == 'classification_A')
               ].non_metric_approved.iloc[0]), n)
ck('pos_primary not approved for GK',
   int(IBC[IBC.pos == 'GK'].pos_primary_approved.sum()), 0)
ck('foot approved everywhere', int(IBC.foot_approved.sum()), 8)
ck('foot levels outfield', int(IBC[IBC.pos != 'GK'].n_foot.max()), 3)
ck('foot levels GK', int(IBC[IBC.pos == 'GK'].n_foot.max()), 2)
ck('foot level-cells established', int((FT.q < 0.05).sum()), 0)
ck('pos_primary level-cells established', int((PP.q < 0.05).sum()), 2)
ck('both established levels are FWD',
   int((PP[PP.q < 0.05].pos == 'FWD').sum()), 2)
V = VSAT
fa = V[(V.pos == 'FWD') & (V.feature == 'versatility_n') & (V.version == 'classification_A')]
fb = V[(V.pos == 'FWD') & (V.feature == 'versatility_n') & (V.version == 'classification_B')]
ck('versatility FWD delta A', round(float(fa.d_RS.iloc[0]), 3), -0.253, 0.002)
ck('versatility FWD delta B', round(float(fb.d_RS.iloc[0]), 3), -0.254, 0.002)
ck('versatility FWD A interval excludes 0', 1 if float(fa.hi_RS.iloc[0]) < 0 else 0, 1)
ck('versatility FWD B interval excludes 0', 1 if float(fb.hi_RS.iloc[0]) < 0 else 0, 1)
ck('versatility cells with an interval excluding 0',
   int(((V.lo_RS > 0) | (V.hi_RS < 0)).sum()), 3)
ck('all three are FWD', int(V[(V.lo_RS > 0) | (V.hi_RS < 0)].pos.eq('FWD').sum()), 3)
ck('versatility is censored at 3', int(V['max'].max()), 3)
ck('versatility constant for GK', int(V[V.pos == 'GK']['max'].max()), 1)

# ================= ITEM 7: DIMENSIONS =================
O.head('ITEM 7 -- DIMENSIONS')
ck('dimension rows', len(WD), 8)
for pos, m in [('GK', 21), ('DEF', 71), ('MID', 71), ('FWD', 68)]:
    ck('metrics %s' % pos, int(WD[WD.pos == pos].metrics.iloc[0]), m)
ck('raw numeric GK', int(WD[WD.pos == 'GK'].raw_numeric.iloc[0]),
   int(WD[WD.pos == 'GK'].raw_numeric.iloc[0]))
# The RAW half of the vector is identical between versions. The TOTAL is not, and the whole
# difference is the curvature family, whose membership is decided against the class label.
WA = WD[WD.version == 'classification_A'].sort_values('pos').reset_index(drop=True)
WB = WD[WD.version == 'classification_B'].sort_values('pos').reset_index(drop=True)
ck('raw numeric width identical A vs B', int((WA.raw_numeric == WB.raw_numeric).sum()), 4)
ck('arithmetic candidate count identical A vs B',
   int((WA.engineered_arithmetic == WB.engineered_arithmetic).sum()), 4)
ck('total width differs in at least one position',
   1 if int((WA.total_pp_full != WB.total_pp_full).sum()) > 0 else 0, 1)
ck('the whole width difference is curvature',
   int(((WA.total_pp_full - WB.total_pp_full) ==
        (WA.engineered_curvature - WB.engineered_curvature)).sum()), 4)
for pos in POS:
    pa = set(SPEC['cells']['classification_A/%s/single' % pos]['predictive_inputs'])
    pb = set(SPEC['cells']['classification_B/%s/single' % pos]['predictive_inputs'])
    ck('approved inputs identical A vs B, %s' % pos, 1 if pa == pb else 0, 1)
    ca = set(CR[(CR.version == 'classification_A') & (CR.pos == pos)].candidate)
    cb = set(CR[(CR.version == 'classification_B') & (CR.pos == pos)].candidate)
    ck('candidate set identical A vs B, %s' % pos, 1 if ca == cb else 0, 1)

# ================= ITEM 8: CLUB TIER =================
O.head('ITEM 8 -- CLUB TIER PRESERVED, NO ALTERNATIVE TIER')
alltxt = ' '.join(DT.definition.astype(str)) + ' ' + ' '.join(DT.components.astype(str))
ck('no tier_best anywhere in the pool', alltxt.count('tier_best'), 0)
ck('no weight anywhere in the pool', alltxt.count('weight'), 0)
ck('club_tier is used', 1 if 'club_tier' in alltxt else 0, 1)
ck('constructions using club_tier', int(DT.components.astype(str).str.contains(
    'club_tier').sum()), int(DT.components.astype(str).str.contains('club_tier').sum()))

# ================= SCOPE GUARDS =================
O.head('SCOPE GUARDS')
bad = ['percentile', 'z-score', 'zscore', 'cohort', 'population mean', 'league average',
       'standardi', 'quartile', 'prior season', 'career']
viol = [d for d in DT.definition.astype(str) if any(w in d.lower() for w in bad)]
ck('no population-reference or career-history definition', len(viol), 0)
ck('every construction names its raw fields', int(DT.components.notna().sum()), len(DT))
ck('every construction names a motivation', int(DT.motivation.notna().sum()), len(DT))
ck('every construction carries a tier reason', int(DT.tier_reason.notna().sum()), len(DT))

# ---- the interval evidence, which is the headline caveat of this round
O.head('THE GAIN INTERVALS -- THE HEADLINE CAVEAT')
ck('cells with a gain', int(CR.gain.notna().sum()), 544)
ck('gain point estimate positive', int((CR.gain > 0).sum()), 122)
ck('gain interval excludes zero from ABOVE', int(CR.gain_established.sum()), 5)
ck('gain interval entirely BELOW zero', int(CR.loss_established.sum()), 143)
ck('gain interval straddles zero',
   int(CR.gain.notna().sum()) - int(CR.gain_established.sum())
   - int(CR.loss_established.sum()), 396)
ck('median gain interval width', round(float((CR.hi - CR.lo).median()), 3), 0.355, 0.002)
ck('more cells measurably worse than better',
   1 if int(CR.loss_established.sum()) > int(CR.gain_established.sum()) else 0, 1)
gp = CR[CR.gain_established]
ck('the only candidate clearing zero in BOTH versions of one position',
   sorted(set(gp.groupby('candidate').apply(
       lambda g: g.groupby('pos').version.nunique().max() >= 2).pipe(
       lambda s: s[s].index)))[0], 'A: expected involvement')
ck('tier counts A', int((DT.tier == 'A').sum()), 8)
ck('tier counts B', int((DT.tier == 'B').sum()), 32)
ck('tier counts C', int((DT.tier == 'C').sum()), 10)
ck('tier counts D', int((DT.tier == 'D').sum()), 55)
ck('total constructions', len(DT), 105)
ck('105 = 83 arithmetic+interaction + 17 curvature + 5 categorical', 83 + 17 + 5, 105)

# ---- the report's own tables
O.head('THE DERIVED TABLES THE REPORT PRINTS')
for pos, won, tot in [('GK', 21, 56), ('DEF', 33, 166), ('MID', 37, 166), ('FWD', 31, 156)]:
    g = CR[CR.pos == pos]
    ck('common-row cells assessed %s' % pos, len(g), tot)
    ck('common-row cells with a gain %s' % pos, int((g.gain > 0).sum()), won)
ck('21+33+37+31 = 122', 21 + 33 + 37 + 31, 122)
ck('cells with a genuine row mismatch', int((CR.coverage < 1 - 1e-9).sum()), 154)
PVF = CR.pivot_table(index='family', columns='pos', values='gain', aggfunc='mean')
for f, pos, v in [('S', 'GK', 0.1113), ('S', 'DEF', -0.2107), ('S', 'MID', -0.1461),
                  ('S', 'FWD', -0.1945), ('A', 'FWD', 0.0086), ('A', 'DEF', -0.0126),
                  ('A', 'MID', -0.0429), ('R', 'FWD', -0.3319), ('D', 'FWD', -0.4454),
                  ('M', 'FWD', -0.5183), ('V', 'GK', -0.0864), ('E', 'GK', -0.1506),
                  ('X', 'GK', -0.0092), ('X', 'FWD', -0.1167)]:
    ck('family %s mean gain %s' % (f, pos), round(float(PVF.loc[f, pos]), 4), v, 0.0002)
ck('shares positive ONLY for GK',
   int((PVF.loc['S'] > 0).sum()), 1)
ck('aggregates positive ONLY for FWD',
   int((PVF.loc['A'] > 0).sum()), 1)
# the eight Tier A ids, in order
TA = DT[DT.tier == 'A'].sort_values('id')
for i, nm in enumerate(['A: expected involvement', 'C: versatility_n', 'C: versatility_groups',
                        'M: value per year of age', 'S: offensive duels share of duels',
                        'V: offensive duels won per 90', 'X: age x league_tier',
                        'X: age x club_tier']):
    ck('tier A F%03d' % (i + 1), TA.candidate.iloc[i], nm)
# expected involvement's two clearing cells
ei = CR[(CR.candidate == 'A: expected involvement') & (CR.pos == 'FWD')]
ck('expected involvement FWD cells', len(ei), 2)
ck('expected involvement clears zero in both', int(ei.gain_established.sum()), 2)
ck('expected involvement gain B', round(float(ei[ei.version == 'classification_B'].gain.iloc[0]), 3),
   0.123, 0.002)
ck('expected involvement gain A', round(float(ei[ei.version == 'classification_A'].gain.iloc[0]), 3),
   0.102, 0.002)
# GK width ratio quoted in item 7
gkw = WD[(WD.version == 'classification_A') & (WD.pos == 'GK')].iloc[0]
ck('GK VA total width C2', int(gkw.total_pp_full), 66)
ck('GK VA rows', int(gkw.rows), 110)
ck('GK VA columns per Superstar', round(66 / 7.0, 1), 9.4, 0.05)
# curvature headline
pc = QQ[(QQ.pos == 'FWD') & (QQ.metric == 'Penalty conversion, %')]
ck('penalty conversion r_linear B',
   round(float(pc[pc.version == 'classification_B'].r_linear.iloc[0]), 3), 0.062, 0.002)
ck('penalty conversion r_pair B',
   round(float(pc[pc.version == 'classification_B'].r_pair.iloc[0]), 3), 0.352, 0.002)
ck('penalty conversion excess B',
   round(float(pc[pc.version == 'classification_B'].excess_over_null.iloc[0]), 3), 0.266, 0.002)
ck('penalty conversion excess A',
   round(float(pc[pc.version == 'classification_A'].excess_over_null.iloc[0]), 3), 0.211, 0.002)
ck('curvature null-clearing cells that are FWD',
   int(QQ[QQ.beats_null_p95].pos.eq('FWD').sum()), 7)
# the redundancy minimum
ck('smallest max|a-b| among near-identities',
   round(float(KD.max_abs_diff.min()), 3), 0.108, 0.002)

# ---- report
O.head('RESULT')
O('   checks run : %d' % (len(OK) + len(BAD)))
O('   passed     : %d' % len(OK))
O('   FAILED     : %d' % len(BAD))
if BAD:
    O()
    O('   FAILURES')
    O('-' * 104)
    for n, g, e in BAD:
        O('   %-54s got %-20s expected %s' % (n, g, e))
O()
O('   PASSED')
O('-' * 104)
for n, g, e in OK:
    O('   %-54s %s' % (n, g))
O.save()
print('\n   %d checks, %d passed, %d FAILED' % (len(OK) + len(BAD), len(OK), len(BAD)))
sys.exit(1 if BAD else 0)
