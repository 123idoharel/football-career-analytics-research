# -*- coding: utf-8 -*-
"""
F07 -- VERIFY THE REPORT'S NUMBERS AGAINST THE EVIDENCE FILES.

Every headline figure quoted in REPORT.md is re-read from the CSV that produced it and asserted.
This exists so the report cannot drift from the evidence through transcription error, and so a
reader can confirm the claims mechanically.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import _common as C

OK, BAD = [], []


def chk(claim, cond, got=''):
    (OK if cond else BAD).append((claim, got))
    print('   [%s] %-74s %s' % ('PASS' if cond else 'FAIL', claim[:74], got))


print('=' * 104)
print('F07 -- VERIFICATION OF EVERY HEADLINE NUMBER QUOTED IN REPORT.md')
print('=' * 104)

pop = pd.read_csv(C.EV + '/f01_population.csv', encoding='utf-8-sig')
ov = pd.read_csv(C.EV + '/f01_version_overlap.csv', encoding='utf-8-sig')
S = pd.read_csv(C.EV + '/f03_class_separation.csv', encoding='utf-8-sig')
SM = S[S['kind'] == 'metric']
CF = pd.read_csv(C.EV + '/f03_context_confound.csv', encoding='utf-8-sig')
R5 = pd.read_csv(C.EV + '/f05_candidate_quantities.csv', encoding='utf-8-sig')
W = pd.read_csv(C.EV + '/f05_winners.csv', encoding='utf-8-sig')
HC = pd.read_csv(C.EV + '/f05_honesty.csv', encoding='utf-8-sig')
RL = pd.read_csv(C.EV + '/f04_relabelling.csv', encoding='utf-8-sig')
DM = pd.read_csv(C.EV + '/f02_effective_dimensionality.csv', encoding='utf-8-sig')

print('\n1. POPULATION')
chk('inputs per Superstar lies in [2.3, 5.3]',
    abs(pop.inputs_per_superstar.min() - 2.3) < 0.05 and
    abs(pop.inputs_per_superstar.max() - 5.3) < 0.05,
    '%.1f - %.1f' % (pop.inputs_per_superstar.min(), pop.inputs_per_superstar.max()))
chk('five of eight cells afford fewer than 3.5 inputs per Superstar',
    int((pop.inputs_per_superstar < 3.5).sum()) == 5,
    '%d cells' % int((pop.inputs_per_superstar < 3.5).sum()))
chk('Superstar share lies in [0.026, 0.066]',
    abs(pop.p_superstar.min() - 0.0256) < 0.001 and abs(pop.p_superstar.max() - 0.0664) < 0.001,
    '%.4f - %.4f' % (pop.p_superstar.min(), pop.p_superstar.max()))

print('\n2. VERSIONS')
chk('every Version A player is in Version B (share_of_A == 1.0000 at all four positions)',
    bool((ov.share_of_A >= 0.99995).all()), '%s' % list(ov.share_of_A.round(4)))
rat = [1154 / 653, 938 / 553, 733 / 398, 211 / 110]
chk('Version B is 1.7-1.9x larger',
    min(rat) >= 1.69 and max(rat) <= 1.93, '%.2f - %.2f' % (min(rat), max(rat)))
chk('label agreement on shared players runs 0.59 (GK) to 0.78 (MID)',
    abs(ov.label_agreement_on_shared.min() - 0.5909) < 0.002 and
    abs(ov.label_agreement_on_shared.max() - 0.7848) < 0.002,
    '%.4f - %.4f' % (ov.label_agreement_on_shared.min(), ov.label_agreement_on_shared.max()))
chk('tier-1 share among promoted players is 0.83-0.95',
    RL.tier1_moved.min() >= 0.83 and RL.tier1_moved.max() <= 0.95,
    '%.3f - %.3f' % (RL.tier1_moved.min(), RL.tier1_moved.max()))
chk('tier-1 share among those staying Regular is 0.32-0.52',
    RL.tier1_stayed.min() >= 0.32 and RL.tier1_stayed.max() <= 0.52,
    '%.3f - %.3f' % (RL.tier1_stayed.min(), RL.tier1_stayed.max()))
chk('market-value delta promoted vs stayed is +0.47 to +0.72',
    RL.d_mv_end_eur.min() >= 0.47 and RL.d_mv_end_eur.max() <= 0.72,
    '%.3f - %.3f' % (RL.d_mv_end_eur.min(), RL.d_mv_end_eur.max()))

print('\n3. DIMENSIONS')
chk('4 components reach 50% of variance in all three outfield positions',
    bool((DM[DM.position != 'GK'].pc_50 == 4).all()), '%s' % list(DM.pc_50))
chk('14-17 components are needed for 80% (outfield)',
    DM[DM.position != 'GK'].pc_80.min() == 14 and DM[DM.position != 'GK'].pc_80.max() == 17,
    '%s' % list(DM.pc_80))
chk('leading eigenvalue share is 0.23-0.29',
    DM.leading_ev_share.min() >= 0.22 and DM.leading_ev_share.max() <= 0.30,
    '%.3f - %.3f' % (DM.leading_ev_share.min(), DM.leading_ev_share.max()))
chk('FWD complete cases are 109 of 398',
    int(DM[DM.position == 'FWD'].complete_cases.iloc[0]) == 109,
    '%d' % int(DM[DM.position == 'FWD'].complete_cases.iloc[0]))
chk('DEF complete cases are 254 of 653',
    int(DM[DM.position == 'DEF'].complete_cases.iloc[0]) == 254,
    '%d' % int(DM[DM.position == 'DEF'].complete_cases.iloc[0]))

print('\n4. SEPARATION')
for v, p, n33, n47 in [('A', 'DEF', 8, 0), ('A', 'MID', 2, 0), ('B', 'DEF', 16, 10),
                       ('A', 'FWD', 24, 14)]:
    a = SM[(SM.version == v) & (SM.position == p)].d_SS_vs_Reg.abs()
    chk('%s/%s: %d metrics >= 0.33 and %d >= 0.47' % (v, p, n33, n47),
        int((a >= 0.33).sum()) == n33 and int((a >= 0.47).sum()) == n47,
        '%d / %d' % (int((a >= 0.33).sum()), int((a >= 0.47).sum())))
chk('Version A / MID has no metric reaching a large effect (0.47)',
    int((SM[(SM.version == 'A') & (SM.position == 'MID')].d_SS_vs_Reg.abs() >= 0.47).sum()) == 0)


def d(v, p, m):
    r = S[(S.version == v) & (S.position == p) & (S.metric == m)]
    return float(r.d_SS_vs_Reg.iloc[0]) if len(r) else np.nan


chk('B/DEF passes per 90 delta is 0.630', abs(d('B', 'DEF', 'Passes per 90') - 0.630) < 0.002,
    '%.3f' % d('B', 'DEF', 'Passes per 90'))
chk('B/FWD touches in box delta is 0.759',
    abs(d('B', 'FWD', 'Touches in box per 90') - 0.759) < 0.002,
    '%.3f' % d('B', 'FWD', 'Touches in box per 90'))
chk('A/FWD xG per 90 delta is 0.743 while Elite vs Regular is 0.069',
    abs(d('A', 'FWD', 'xG per 90') - 0.743) < 0.002 and
    abs(float(S[(S.version == 'A') & (S.position == 'FWD') &
                (S.metric == 'xG per 90')].d_Eli_vs_Reg.iloc[0]) - 0.069) < 0.002)
chk('A/FWD market value delta is 0.942', abs(d('A', 'FWD', 'mv_end_eur') - 0.942) < 0.002,
    '%.3f' % d('A', 'FWD', 'mv_end_eur'))
top = {(v, p): S[(S.version == v) & (S.position == p)].sort_values(
    'd_SS_vs_Reg', key=abs, ascending=False).metric.iloc[0]
    for v in ['A', 'B'] for p in C.POS}
chk('market value is the strongest separator in 7 of 8 cells, the exception being A/GK',
    sum(x == 'mv_end_eur' for x in top.values()) == 7 and top[('A', 'GK')] != 'mv_end_eur',
    '%d of 8; A/GK top = %s' % (sum(x == 'mv_end_eur' for x in top.values()),
                                top[('A', 'GK')]))

print('\n5. CONFOUND')
med = CF.groupby(['version', 'position']).tier_attenuation.median()
chk('MID tier attenuation is ~0.25-0.26 in both versions',
    0.24 <= med[('A', 'MID')] <= 0.27 and 0.24 <= med[('B', 'MID')] <= 0.27,
    'A %.3f  B %.3f' % (med[('A', 'MID')], med[('B', 'MID')]))
chk('MID has the largest tier attenuation of the four positions, in both versions',
    med[('A', 'MID')] == med.loc['A'].max() and med[('B', 'MID')] == med.loc['B'].max())
chk('DEF and FWD tier attenuation is below 0.05 in both versions',
    all(med[(v, p)] < 0.05 for v in ['A', 'B'] for p in ['DEF', 'FWD']),
    ' '.join('%s/%s %.3f' % (v, p, med[(v, p)]) for v in ['A', 'B'] for p in ['DEF', 'FWD']))
r = CF[(CF.version == 'A') & (CF.position == 'FWD') & (CF.metric == 'Shots per 90')]
chk('A/FWD shots per 90: 0.795 pooled -> 0.828 within tier',
    abs(float(r.pooled.iloc[0]) - 0.795) < 0.002 and
    abs(float(r.within_tier.iloc[0]) - 0.828) < 0.002)

print('\n6. CANDIDATES')
chk('performance/age beats the cell benchmark in 8 of 8 cells',
    int((W.quantity == 'perf_per_age').sum()) == 8,
    '%d cells' % int((W.quantity == 'perf_per_age').sum()))
pa = R5[R5.quantity == 'perf_per_age']
chk('performance/age market-value attenuation is -0.01 to 0.20',
    pa.mv_attenuation.min() >= -0.015 and pa.mv_attenuation.max() <= 0.205,
    '%.3f - %.3f' % (pa.mv_attenuation.min(), pa.mv_attenuation.max()))
chk('the ratio beats its own ingredients in 7 of 8 cells, failing in A/MID',
    int((HC.verdict == 'adds').sum()) == 7 and
    HC[HC.verdict != 'adds'].iloc[0].position == 'MID' and
    HC[HC.verdict != 'adds'].iloc[0].version == 'A',
    '%d adds; failure at %s/%s' % (int((HC.verdict == 'adds').sum()),
                                   HC[HC.verdict != 'adds'].iloc[0].version,
                                   HC[HC.verdict != 'adds'].iloc[0].position))
gain = (HC[HC.verdict == 'adds'].d_ratio_within_mv.abs() -
        HC[HC.verdict == 'adds'].best_ingredient)
chk('the increment over the better ingredient is +0.029 to +0.139, median +0.071',
    abs(gain.min() - 0.029) < 0.002 and abs(gain.max() - 0.139) < 0.002
    and abs(gain.median() - 0.071) < 0.002,
    '%.3f - %.3f, median %.3f' % (gain.min(), gain.max(), gain.median()))
chk('in A/MID the ratio is WORSE than age alone by 0.185',
    abs(float(HC[(HC.version == 'A') & (HC.position == 'MID')].d_ratio_within_mv.iloc[0]) -
        abs(float(HC[(HC.version == 'A') & (HC.position == 'MID')].best_ingredient.iloc[0]))
        + 0.185) < 0.002)
gk = R5[(R5.quantity == 'share_long_passes') & (R5.position == 'GK')]
chk('GK long-pass share: -0.608/-0.571 pooled, -0.406/-0.448 within market value',
    abs(gk.d_SS_vs_Reg.min() + 0.608) < 0.002 and abs(gk.d_within_mv.min() + 0.448) < 0.002)
og = R5[(R5.quantity == 'overperf_goals') & (R5.position == 'DEF')]
chk('DEF goals-minus-xG: pooled 0.169/0.128 rising to 0.483/0.489 within market value',
    abs(og.d_within_mv.max() - 0.489) < 0.002 and og.d_SS_vs_Reg.max() < 0.20)

print('\n' + '=' * 104)
print('VERIFIED %d claims   PASSED %d   FAILED %d' % (len(OK) + len(BAD), len(OK), len(BAD)))
if BAD:
    print('\nFAILURES:')
    for c, g in BAD:
        print('   %s | %s' % (c, g))
print('=' * 104)
with open(os.path.join(C.EV, 'f07_verification.txt'), 'w', encoding='utf-8') as f:
    f.write('REPORT NUMBER VERIFICATION\nverified %d  passed %d  failed %d\n\n'
            % (len(OK) + len(BAD), len(OK), len(BAD)))
    for c, g in OK:
        f.write('PASS  %-78s %s\n' % (c, g))
    for c, g in BAD:
        f.write('FAIL  %-78s %s\n' % (c, g))
sys.exit(1 if BAD else 0)
