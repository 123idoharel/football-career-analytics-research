# -*- coding: utf-8 -*-
"""
H07 -- VERIFIER FOR PART III.

Re-derives every quantitative claim REPORT_PART_III.md makes, from the evidence CSVs, and fails
loudly on any mismatch. The report is written against this file's output; if a number in the report
is not checked here, it is not a number the reader should rely on.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, Out, fmt

O = Out('h07_verify_part3.txt')
O.head('H07 -- VERIFIER FOR PART III')

OK, BAD = [], []


def ck(name, got, exp, tol=1e-9):
    good = (abs(float(got) - float(exp)) <= tol) if not isinstance(exp, str) else (got == exp)
    (OK if good else BAD).append((name, got, exp))
    return good


def load(n):
    return pd.read_csv(os.path.join(EV, n), encoding='utf-8-sig')


MS = load('h01_metric_shape.csv')
EC = load('h01_econ_log.csv')
PR = load('h02_pairs.csv')
VEP = load('h02_volume_efficiency.csv')
SH = load('h02_shares.csv')
PL = load('h03_pool.csv')
CS = load('h03_candidate_summary.csv')
TRF = load('h03_transform.csv')
XP = load('h04_interaction_pool.csv')
XS = load('h04_interaction_summary.csv')
SC = load('h04_conditioning_scan.csv')
DT = load('h06_decision_table.csv')
A1 = MS[MS.version == 'classification_A']
IP = PL[PL.coverage >= 0.50]

# ---- 1. h01 distributions
ck('h01 Version A metric-cells', len(A1), 231)
ck('h01 all metric-cells', len(MS), 462)
ck('h01 median skew A', round(float(A1.skewness.median()), 2), 0.92, 0.005)
ck('h01 skew > 2 in A', int((A1.skewness > 2).sum()), 21)
ck('h01 zero share > 0.20 in A', int((A1.zero_share > 0.2).sum()), 27)
ck('h01 zero share > 0.50 in A', int((A1.zero_share > 0.5).sum()), 9)
ck('h01 uncorrected non-monotone > 0.02', int((MS.nonlin_gap_raw > 0.02).sum()), 125)
ck('h01 corrected non-monotone > 0.02', int((MS.nonlin_gap > 0.02).sum()), 22)
ck('h01 corrected non-monotone FWD', int(((MS.nonlin_gap > 0.02) & (MS.pos == 'FWD')).sum()), 12)
ck('h01 corrected non-monotone GK', int(((MS.nonlin_gap > 0.02) & (MS.pos == 'GK')).sum()), 7)
ck('h01 GK null eta2', round(float(MS[MS.pos == 'GK'].eta2_null.max()), 4), 0.0826, 0.0002)
ck('h01 econ log helps', int((EC.gain > 0).sum()), 1)
ck('h01 econ field-cells', len(EC), 16)

# ---- 2. h02 structure
ck('h02 pairs GK', int((PR.pos == 'GK').sum()), 210)
ck('h02 pairs DEF', int((PR.pos == 'DEF').sum()), 2485)
ck('h02 near-identities', int((PR.rho.abs() >= 0.97).sum()), 9)
ck('h02 tight pairs 0.80-0.97',
   int(((PR.rho.abs() >= 0.80) & (PR.rho.abs() < 0.97)).sum()), 108)
ck('h02 VE pairs', len(VEP), 62)
ck('h02 VE trade-off rho < -0.15', int((VEP.rho < -0.15).sum()), 5)
ck('h02 VE aligned rho > 0.5', int((VEP.rho > 0.5).sum()), 8)
ck('h02 VE not aligned', int((VEP.rho <= 0.5).sum()), 54)
ck('h02 share subtype-cells', len(SH), 49)
ck('h02 mean |rho| child-parent', round(float(SH.rho_child_parent.abs().mean()), 3), 0.533, 0.002)
ck('h02 mean volume removed', round(float(SH.volume_removed.mean()), 3), 0.250, 0.002)

# ---- 3. h03 pool
ck('h03 candidate-cells', len(PL), 456)
ck('h03 distinct candidates', int(PL.candidate.nunique()), 72)
ck('h03 in pool (cov >= 0.50)', len(IP), 440)
for f, n in [('S', 21), ('V', 17), ('R', 15), ('D', 3), ('A', 6), ('E', 4), ('M', 4), ('T', 2)]:
    ck('h03 family %s candidates' % f, int(PL[PL.family == f].candidate.nunique()), n)
ck('h03 cells beating best component', int((IP.gain_dRS > 0).sum()), 98)
ck('h03 established on Reg|Sup', int(IP.est_RS.sum()), 81)
ck('h03 established on Eli|Sup', int(IP.est_ES.sum()), 30)
ck('h03 transform field-cells', len(TRF), 16)
ck('h03 transform log helps', int((TRF.gain > 0).sum()), 1)
# the two leaders by gain
lead = CS.sort_values('mean_gain', ascending=False)
ck('h03 top gain candidate', lead.candidate.iloc[0], 'S: offensive duels share of duels')
ck('h03 top gain value', round(float(lead.mean_gain.iloc[0]), 4), 0.0934, 0.0002)
ck('h03 second gain candidate', lead.candidate.iloc[1], 'A: expected involvement')
# the novelty leader
nov = CS.sort_values('novelty', ascending=False)
ck('h03 novelty leader', nov.candidate.iloc[0], 'R: chance quality created')
ck('h03 novelty leader value', round(float(nov.novelty.iloc[0]), 3), 0.585, 0.002)
# the Part II survivor, re-read
pp = CS[CS.candidate == 'S: progressive passes share of passes'].iloc[0]
ck('h03 progression_share gain', round(float(pp.mean_gain), 4), -0.2273, 0.0005)
ck('h03 progression_share novelty', round(float(pp.novelty), 3), 0.354, 0.002)
# market value is the dominant single variable
mv = CS[CS.candidate == 'M: value per year of age'].iloc[0]
ck('h03 value-per-age mean |dRS|', round(float(mv.mean_absdRS), 3), 0.775, 0.002)
ck('h03 value-per-age best comp', round(float(mv.best_comp), 3), 0.753, 0.002)

# ---- 4. h04 conditional
ck('h04 conditioning cells', len(SC), 165)
wp = SC[SC.min_n >= 5]
ck('h04 well-powered cells', len(wp), 110)
med = wp.groupby('conditioner').spread.median().sort_values(ascending=False)
ck('h04 top conditioner', med.index[0], 'age')
ck('h04 top conditioner spread', round(float(med.iloc[0]), 3), 0.367, 0.002)
ck('h04 second conditioner', med.index[1], 'club_tier')
ck('h04 interaction candidates', int(XP.candidate.nunique()), 11)
ck('h04 interactions with a gain', int((XS.mean_gain > 0).sum()), 2)
xl = XS.sort_values('mean_gain', ascending=False)
ck('h04 top interaction', xl.candidate.iloc[0], 'X: age x league_tier')
ck('h04 top interaction gain', round(float(xl.mean_gain.iloc[0]), 4), 0.0880, 0.0002)
ck('h04 second interaction', xl.candidate.iloc[1], 'X: age x club_tier')
ck('h04 second interaction gain', round(float(xl.mean_gain.iloc[1]), 4), 0.0471, 0.0002)
# both age x environment terms fail for forwards
bp = XP.pivot_table(index='candidate', columns='pos', values='gain_dRS', aggfunc='mean')
ck('h04 age x league_tier FWD negative',
   1 if bp.loc['X: age x league_tier', 'FWD'] < 0 else 0, 1)
ck('h04 age x club_tier FWD negative',
   1 if bp.loc['X: age x club_tier', 'FWD'] < 0 else 0, 1)

# ---- 5. h06 decisions
ck('h06 decisions', len(DT), 90)
for t, n in [('A', 5), ('B', 26), ('C', 10), ('D', 40), ('R', 9)]:
    ck('h06 tier %s' % t, int((DT.tier == t).sum()), n)
ck('h06 constructions proposed', int((DT.tier != 'R').sum()), 81)
ck('h06 tier A + B + C', int(DT.tier.isin(['A', 'B', 'C']).sum()), 41)
tA = set(DT[DT.tier == 'A'].candidate)
for c in ['M: value per year of age', 'S: offensive duels share of duels',
          'V: offensive duels won per 90', 'X: age x league_tier', 'X: age x club_tier']:
    ck('h06 tier A contains %s' % c[:28], 1 if c in tA else 0, 1)
ck('h06 categories', int(DT.category.nunique()), 10)
# the pool total the report quotes
ck('h06 pool size (constructions)', int(DT[DT.tier != 'R'].candidate.nunique()), 81)

# ---- 6. scope guards -- nothing in the pool uses a population reference
bad_words = ['percentile', 'z-score', 'zscore', 'rank of', 'cohort', 'population mean',
             'league average', 'standardi']
viol = [c for c in DT.definition.astype(str) if any(w in c.lower() for w in bad_words)]
ck('h06 no population-reference definitions', len(viol), 0)
# every construction names its components and a motivation
ck('h06 every construction has components',
   int(DT[DT.tier != 'R'].components.notna().sum()), int((DT.tier != 'R').sum()))
ck('h06 every construction has a motivation',
   int(DT[DT.tier != 'R'].motivation.notna().sum()), int((DT.tier != 'R').sum()))

# ---- 7. the report's own derived tables
POOL = pd.concat([IP, XP], ignore_index=True, sort=False)
ck('report total candidate-cells', len(PL) + len(XP), 544)
ck('report within-position pairs', len(PR), 7458)
ck('report mean |rho| share-parent', round(float(SH.rho_share_parent.abs().mean()), 4),
   0.2826, 0.0002)
for f, n in [('S', 0.245), ('V', 0.071), ('R', 0.252), ('D', 0.393), ('A', 0.141),
             ('E', 0.201), ('M', 0.346), ('T', 0.000), ('X', 0.100)]:
    ck('report family %s mean novelty' % f,
       round(float(POOL[POOL.family == f].novelty.mean()), 3), n, 0.0015)
BP = PL[PL.coverage >= 0.50].pivot_table(index='family', columns='pos', values='gain_dRS',
                                         aggfunc='mean')
ck('report GK shares family mean', round(float(BP.loc['S', 'GK']), 3), 0.111, 0.0015)
ck('report FWD aggregates family mean', round(float(BP.loc['A', 'FWD']), 3), 0.009, 0.0015)
# offensive duels volume/efficiency range, quoted for F03
od = VEP[VEP.volume.str.contains('Offensive')]
ck('report offensive duels rho min', round(float(od.rho.min()), 3), -0.232, 0.002)
ck('report offensive duels rho max', round(float(od.rho.max()), 3), 0.123, 0.002)
# the per-position candidate-cell counts quoted in section 6
for pos, won, tot in [('GK', 21, 52), ('DEF', 35, 162), ('MID', 35, 162), ('FWD', 29, 152)]:
    sub = POOL[POOL.pos == pos]
    ck('report %s cells assessed' % pos, len(sub), tot)
    ck('report %s cells with a gain' % pos, int((sub.gain_dRS > 0).sum()), won)

# ---- report
O('   checks run : %d' % (len(OK) + len(BAD)))
O('   passed     : %d' % len(OK))
O('   FAILED     : %d' % len(BAD))
O()
if BAD:
    O('   FAILURES')
    O('-' * 104)
    for n, g, e in BAD:
        O('   %-52s got %-22s expected %s' % (n, g, e))
    O()
O('   PASSED')
O('-' * 104)
for n, g, e in OK:
    O('   %-52s %s' % (n, g))
O.save()
print('\n   %d checks, %d passed, %d FAILED' % (len(OK) + len(BAD), len(OK), len(BAD)))
sys.exit(1 if BAD else 0)
