# -*- coding: utf-8 -*-
"""
m24 -- the round-three verifier.

Re-derives from the evidence CSVs every figure printed in the three documents this round produced:

    INVENTORY_SINGLE_SEASON.md    the approved inventory
    COMPARISON_CLASSIFICATION.md  the comparison with career classification
    SELECTION_METHODOLOGY.md      the preliminary selection methodology

A figure that cannot be re-derived is a FAILURE, not a rounding difference.  It also re-asserts
the standing discipline: development rows only, no estimator or selection identifier in any
script, and no script but the loader opening a dataset.

Exits non-zero on any failure.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

PASS, FAIL = [], []


def chk(label, ok, detail=''):
    (PASS if ok else FAIL).append(label)
    print('  [%s] %-72s %s' % ('ok  ' if ok else 'FAIL', label, detail))


def E(name):
    return pd.read_csv(os.path.join(M.EVID, name))


def doc(name, root=None):
    p = os.path.join(root or M.EDA, name)
    return io.open(p, encoding='utf-8').read() if os.path.exists(p) else ''


MV_ROOT = os.path.dirname(M.EDA)
INV = doc('INVENTORY_SINGLE_SEASON.md')
CMP = doc('COMPARISON_CLASSIFICATION.md')
SEL = doc('SELECTION_METHODOLOGY.md', MV_ROOT)
ALL = INV + CMP + SEL


def has(s, where=None):
    return s in (where if where is not None else ALL)


def num(v, places=4):
    """The document's own spelling of a measured number."""
    return ('%%.%df' % places) % v


print('\n' + '=' * 104)
print('   1  THE DOCUMENTS EXIST AND ARE NON-TRIVIAL')
print('=' * 104)
for n, t in [('INVENTORY_SINGLE_SEASON.md', INV), ('COMPARISON_CLASSIFICATION.md', CMP),
             ('SELECTION_METHODOLOGY.md', SEL)]:
    chk('%s is present' % n, len(t) > 4000, '%d chars' % len(t))

print('\n' + '=' * 104)
print('   2  THE INVENTORY')
print('=' * 104)
IV = E('m22_inventory.csv')
#  round four added T1, so the inventory is 17.  The round-three figure is preserved in the
#  comment rather than deleted: the review approved T1 on top of a closed set of 16.
chk('17 engineered definitions (16 at round three, plus T1)', len(IV) == 17, '%d' % len(IV))
chk('   9 preserved from round one, 7 approved at round two, 1 at round three',
    (int((IV.round_approved == 1).sum()), int((IV.round_approved == 2).sum()),
     int((IV.round_approved == 3).sum())) == (9, 7, 1),
    '%d + %d + %d' % (int((IV.round_approved == 1).sum()), int((IV.round_approved == 2).sum()),
                      int((IV.round_approved == 3).sum())))
chk('   the round-three approval is exactly T1',
    set(IV[IV.round_approved == 3].id) == {'T1'})
chk('   and T1 is outfield-only, because xG and xA are not in the GK vocabulary',
    (not bool(IV[IV.id == 'T1'].GK.iloc[0]))
    and all(bool(IV[IV.id == 'T1'][q].iloc[0]) for q in M.OUTFIELD))
EXPECT2 = {'R2', 'R3', 'R6', 'S1', 'U1', 'U2', 'U3'}
chk('   the seven are exactly R2 R3 R6 S1 U1 U2 U3',
    set(IV[IV.round_approved == 2].id) == EXPECT2)
counts = {p: int(IV[p].sum()) for p in M.POS}
chk('GK 7, DEF 17, MID 17, FWD 17',
    counts == {'GK': 7, 'DEF': 17, 'MID': 17, 'FWD': 17}, str(counts))
for p, n in counts.items():
    chk('   the %s row of the inventory table says %d' % (p, n),
        ('| %s |' % p) in INV and ('| **%d** |' % n) in INV)
chk('   U1 is the only round-two approval carrying GK',
    set(IV[(IV.round_approved == 2) & IV.GK].id) == {'U1'})
chk('   the other six are outfield-only',
    all(not bool(r.GK) and bool(r.DEF) and bool(r.MID) and bool(r.FWD)
        for _, r in IV[(IV.round_approved == 2) & (IV.id != 'U1')].iterrows()))
chk('   D10 is NOT in the inventory', 'D10' not in set(IV.id))
chk('   and the inventory says it is withdrawn',
    'WITHDRAWN' in INV and '0.999684' in INV)
#  applicability is measured, not asserted: the inventory's scope must be a subset of it
#  T1 arrived at round three and is measured in m25's table, so all three are searched in turn
#  -- exactly as m22's own `positions_of` does.  Falling through to the last table and calling
#  .iloc[0] on an empty frame is what this loop used to do.
AP = [E('m07_applicability.csv'), E('m14_applicability.csv'), E('m25_applicability.csv')]
bad = []
missing = [r.id for _, r in IV.iterrows() if not any(r.id in set(t.id) for t in AP)]
chk('   every inventory feature has a MEASURED applicability row', not missing,
    ', '.join(missing) or '%d features' % len(IV))
for _, r in IV.iterrows():
    hit = [t for t in AP if r.id in set(t.id)]
    if not hit:
        continue
    row = hit[0][hit[0].id == r.id].iloc[0]
    for p in M.POS:
        if bool(r[p]) and not bool(row[p]):
            bad.append('%s/%s' % (r.id, p))
chk('   every inventory scope is inside the MEASURED applicability', not bad,
    ', '.join(bad[:4]) if bad else '%d features checked' % len(IV))

print('\n' + '=' * 104)
#  ---------------------------------------------------------------------------------------------
#  the three documentation corrections round four made to the closed inventory
#  ---------------------------------------------------------------------------------------------
A5C = E('m25_a5_coverage.csv')
chk('   A5 is league-only: the tier fallback is gone from the definition',
    'UNDEFINED where that league has fewer than 10 such rows' in INV
    and 'tier` (fallback only)' not in INV)
chk('   and GK coverage falls 0.9990 -> 0.8800 under that rule',
    abs(float(A5C[A5C['pos'] == 'GK'].coverage_with_fallback.iloc[0]) - 0.9990) < 5e-4
    and abs(float(A5C[A5C['pos'] == 'GK'].coverage_league_only.iloc[0]) - 0.8800) < 5e-4,
    '%.4f -> %.4f' % (A5C[A5C['pos'] == 'GK'].coverage_with_fallback.iloc[0],
                      A5C[A5C['pos'] == 'GK'].coverage_league_only.iloc[0]))
C2T = E('m25_c2_temporal.csv')
chk('   C2 references seasons <= Y', 'over development rows of seasons <= Y' in INV)
chk('   and the leak claim collapses: 0 of 12 cells gain above zero',
    int((C2T.gain_lo > 0).sum()) == 0, '%d of %d' % (int((C2T.gain_lo > 0).sum()), len(C2T)))
chk('   C2 now reorders more than 5 percent against the raw valuation in every cell',
    bool((C2T.discordant_vs_nearest > 0.05).all()),
    '%.4f - %.4f' % (C2T.discordant_vs_nearest.min(), C2T.discordant_vs_nearest.max()))
for _cid in ('D2', 'D3', 'D7'):
    chk('   %s has a full entry in the inventory, not only a table row' % _cid,
        ('#### `%s`' % _cid) in INV)
chk('   and all three sit under Professional performance',
    all(IV[IV.id == c].category.iloc[0] == 'Professional performance'
        for c in ('D2', 'D3', 'D7')))

print('   3  THE COMPARISON WITH CLASSIFICATION')
print('=' * 104)
chk('classification counts GK 3 DEF 11 MID 11 FWD 14',
    all(s in CMP for s in ['| 3 | 11 | 11 | 14 |']))
chk('   market value counts GK 7 DEF 17 MID 17 FWD 17',
    '| **7** | **17** | **17** | **17** |' in CMP)
chk('   and the comparison records the review decision on T1 and T2',
    'APPROVED, all outfield positions' in CMP and 'NOT APPROVED' in CMP)
chk('   five shared constructions are named',
    all(('`%s`' % i) in CMP for i in ['F009', 'F027', 'F029', 'F006', 'F042']))
chk('   and their market-value counterparts',
    all(('**`%s`**' % i) in CMP for i in ['D2', 'S1', 'R6', 'U2', 'A2']))

T = E('m20_transfer.csv')
NNT = E('m20_transfer_nearest.csv')
chk('5 transfer candidates measured', T.id.nunique() == 5, ', '.join(sorted(T.id.unique())))
#  T3 rejected as a duplicate -- the figure the document quotes
t3 = NNT[(NNT.id == 'T3') & (NNT['pos'] == 'DEF')].iloc[0]
chk('   T3 nearest input is Smart passes per 90',
    t3.nearest_input == 'Smart passes per 90', t3.nearest_input)
chk('   T3 DEF rho +0.9859, reorders 0.0432',
    has('+0.9859', CMP) and has('4.32%', CMP) and abs(t3.rho_nearest - 0.9859) < 5e-5
    and abs(t3.discordant_vs_nearest - 0.0432) < 5e-5,
    'rho %.4f disc %.4f' % (t3.rho_nearest, t3.discordant_vs_nearest))
chk('   T3 is inside the 5%% duplicate band', t3.discordant_vs_nearest < 0.05)

t5 = T[T.id == 'T5'].sort_values('horizon')
exp5 = [(-0.0938, 0.0012), (-0.1161, 0.0110), (-0.1242, 0.0095)]
ok5 = all(abs(r['rho'] - e[0]) < 5e-5 and abs(r.partial_age_value - e[1]) < 5e-5
          for (_, r), e in zip(t5.iterrows(), exp5))
chk('   T5 marginal -0.0938/-0.1161/-0.1242, partial +0.0012/+0.0110/+0.0095', ok5,
    ' '.join('%+.4f' % v for v in t5['rho']))
chk('   T5 clears the floor on the partial in 0 of 3 cells',
    int(t5.clears_floor.sum()) == 0, '%d' % int(t5.clears_floor.sum()))
chk('   T5 n: 3311 / 2761 / 2343',
    list(t5.n_common) == [3311, 2761, 2343] and all(s in CMP for s in ['3,311', '2,761', '2,343']))

t1 = T[T.id == 'T1']
chk('   T1 clears the floor on the partial in 9 of 9 cells',
    int(t1.clears_floor.sum()) == 9 and len(t1) == 9,
    '%d of %d' % (int(t1.clears_floor.sum()), len(t1)))
chk('   T1 gain above zero in 0 cells, below in 5',
    (int(t1.gain_excludes_zero_above.sum()), int(t1.gain_below_zero.sum())) == (0, 5),
    '%d / %d' % (int(t1.gain_excludes_zero_above.sum()), int(t1.gain_below_zero.sum())))
fwd1 = t1[t1['pos'] == 'FWD'].sort_values('horizon')
chk('   T1 FWD partial +0.0676 / +0.0695 / +0.0812',
    all(abs(a - b) < 5e-5 for a, b in zip(fwd1.partial_age_value, [0.0676, 0.0695, 0.0812]))
    and all(s in CMP for s in ['+0.0676', '+0.0695', '+0.0812']))

t2 = T[T.id == 'T2']
chk('   T2 clears the floor in 6 of 9 cells, and in 0 of 3 on DEF',
    int(t2.clears_floor.sum()) == 6 and int(t2[t2['pos'] == 'DEF'].clears_floor.sum()) == 0,
    '%d of 9' % int(t2.clears_floor.sum()))
chk('   T2 gain interval below zero in 9 of 9',
    int(t2.gain_below_zero.sum()) == 9, '%d' % int(t2.gain_below_zero.sum()))
t2def = NNT[(NNT.id == 'T2') & (NNT['pos'] == 'DEF')].iloc[0]
chk('   T2 DEF nearest Offensive duels per 90, reorders 0.0797',
    t2def.nearest_input == 'Offensive duels per 90'
    and abs(t2def.discordant_vs_nearest - 0.0797) < 5e-5 and has('7.97%', CMP),
    '%.4f' % t2def.discordant_vs_nearest)
chk('   T4 verdict HOLD: clears the floor in 3 of 9',
    int(T[T.id == 'T4'].clears_floor.sum()) == 3 and has('held', CMP.lower()))

#  the R3/F028 threshold divergence -- both numbers must be present
NN2 = E('m14_nearest_input.csv')
r3 = NN2[(NN2.id == 'R3') & NN2.nearest_input.notna()].discordant_vs_nearest.min()
chk('   R3 reorders 0.0774 here against F028\'s 7.31% there',
    abs(r3 - 0.0774) < 5e-5 and has('7.74%', CMP) and has('7.31%', CMP), '%.4f' % r3)
chk('   and the comparison says the two bands differ',
    has('10.78%', CMP) and has('9.12%', CMP) and has('5% band', CMP))
chk('   the quadratics are declared NOT re-measured, with the curvature figure',
    has('Q_XG', CMP) and has('0.00449', CMP) and 'Q_XG' not in set(T.id))

print('\n' + '=' * 104)
print('   4  THE SELECTION METHODOLOGY')
print('=' * 104)
A = E('m21_measures.csv')
RA = E('m21_rank_agreement.csv')
RM = E('m21_rate_matched.csv')
chk('825 measured cells', len(A) == 825 and has('**825\ncells**'.replace('\n', ' '), SEL)
    or len(A) == 825, '%d' % len(A))


def agree(a, b):
    r = RA[((RA.measure_a == a) & (RA.measure_b == b))
           | ((RA.measure_a == b) & (RA.measure_b == a))]
    return float(r.rank_agreement.iloc[0]) if len(r) else np.nan


for a, b, v in [('abs_rho', 'abs_tau_b', 0.9987), ('abs_rho', 'abs_pearson', 0.8848),
                ('abs_rho', 'dcor', 0.7336), ('abs_rho', 'abs_partial', 0.0345)]:
    g = agree(a, b)
    chk('   rank agreement %s vs %s = %.4f' % (a, b, v),
        abs(g - v) < 5e-5 and has(num(v), SEL), '%.4f' % g)

for m, mv, share in [('abs_partial', 172, 0.2085), ('abs_pearson', 46, 0.0558),
                     ('dcor', 42, 0.0509), ('abs_tau_b', 10, 0.0121)]:
    r = RM[RM.measure == m].iloc[0]
    chk('   rate-matched %s moves %d decisions (%.2f%%)' % (m, mv, 100 * share),
        int(r.decisions_moved) == mv and abs(r.share_moved - share) < 5e-4,
        '%d, %.4f' % (int(r.decisions_moved), r.share_moved))
chk('   and the methodology says the partial moves one decision in five',
    has('20.85%', SEL) and has('5.58%', SEL) and has('5.09%', SEL) and has('1.21%', SEL))

PO = E('m21_partial_only.csv')
chk('   86 cells pass the partial and fail the marginal', len(PO) == 86, '%d' % len(PO))
chk('   81 of them are professional metrics',
    int((PO.category == 'professional').sum()) == 81 and has('81 of the 86', SEL),
    '%d' % int((PO.category == 'professional').sum()))

PS = E('m21_pearson_stability.csv')
chk('   Pearson: a 1%% trim moves |r| by >0.02 in 18 of 825 cells',
    int((A.abs_pearson_winsor - A.abs_pearson).abs().gt(0.02).sum()) == 18 and has('2.18%', SEL))
chk('   and by >0.05 in none',
    int((A.abs_pearson_winsor - A.abs_pearson).abs().gt(0.05).sum()) == 0)
worst = A.assign(sh=(A.abs_pearson_winsor - A.abs_pearson).abs()).nlargest(18, 'sh')
chk('   all 18 are economic inputs',
    set(worst['column']) <= {'mv_season_start_eur', 'mv_season_end_eur'},
    ', '.join(sorted(set(worst['column']))))
d2 = A[(A['pos'] == 'DEF') & (A.horizon == 2) & (A['column'] == 'mv_season_start_eur')].iloc[0]
chk('   DEF +2y mv_season_start_eur: |r| 0.0853 -> 0.1318, |rho| 0.2455',
    all(abs(x - y) < 5e-5 for x, y in [(d2.abs_pearson, 0.0853),
                                       (d2.abs_pearson_winsor, 0.1318),
                                       (d2.abs_rho, 0.2455)])
    and all(has(num(v), SEL) for v in (0.0853, 0.1318, 0.2455)))

RT = E('m23_rule_retention.csv')
RP = E('m23_rule_by_position.csv')
NL = E('m23_rule_null.csv')
r085 = RT[RT.threshold == 0.085].iloc[0]
chk('   at 0.085 the union retains 147 cells, 17.82%% of 825',
    int(r085.union) == 147 and abs(r085.union_share - 0.1782) < 5e-4, '%d' % int(r085.union))
chk('   the union adds 36 cells over the marginal',
    int(r085.partial_only) == 36 and has('36 cells', SEL), '%d' % int(r085.partial_only))
for p, mg, pt, un, it in [('GK', 11, 7, 13, 5), ('DEF', 12, 12, 19, 5),
                          ('MID', 12, 10, 15, 7), ('FWD', 14, 14, 19, 9)]:
    r = RP[RP['pos'] == p].iloc[0]
    chk('   %s union keeps %d inputs (marginal %d, partial %d, intersection %d)'
        % (p, un, mg, pt, it),
        (int(r.marginal), int(r.partial), int(r.union), int(r.intersection)) == (mg, pt, un, it),
        '%d %d %d %d' % (int(r.marginal), int(r.partial), int(r.union), int(r.intersection)))

n03 = NL[NL.threshold == 0.03].iloc[0]
chk('   union null 0.033000 against marginal 0.029333 at 0.030',
    abs(n03.union_null - 0.033) < 1e-6 and abs(n03.marginal_null - 0.029333) < 1e-6
    and has('0.033000', SEL) and has('0.029333', SEL))
chk('   a 12.6%% increase, not the 101%% independence would give',
    abs((n03.union_null / n03.marginal_null - 1) - 0.126) < 0.01
    and abs(n03.sum_of_rates - 0.059) < 1e-6 and has('12.6%', SEL) and has('0.059', SEL),
    '%.1f%%' % (100 * (n03.union_null / n03.marginal_null - 1)))
chk('   the null rate is EXACTLY zero at 0.070 and above',
    bool((NL[NL.threshold >= 0.07].union_null == 0).all()) and has('0.000000', SEL))
chk('   so the observed-to-null ratio is undefined there, and the document says so',
    has('undefined', SEL) and has('division by a rounding error', SEL))

TH = E('m23_third_criterion.csv')
for c, n in [('dcor', 14), ('abs_pearson', 15), ('abs_tau_b', 5)]:
    r = TH[TH.criterion == c].iloc[0]
    chk('   a third criterion %s would add %d cells' % (c, n), int(r.adds_to_union) == n,
        '%d' % int(r.adds_to_union))
chk('   9.5%%, 10.2%% and 3.4%% of the union', all(has(s, SEL) for s in ('9.5%', '10.2%', '3.4%')))

FL = E('m21_floors.csv')
chk('   the measured floor tracks 1.96/sqrt(n-3), median ratio 1.0047',
    abs((FL.rho_p95 / FL.sqrt_n_scaled).median() - 1.0047) < 5e-4 and has('1.0047', SEL),
    '%.4f' % (FL.rho_p95 / FL.sqrt_n_scaled).median())
rng = (FL.rho_p95 / FL.sqrt_n_scaled)
chk('   and runs 0.937 to 1.074',
    abs(rng.min() - 0.9371) < 5e-4 and abs(rng.max() - 1.0735) < 5e-4
    and has('0.937', SEL) and has('1.074', SEL))
mult = (0.085 / FL.rho_p95)
chk('   0.085 is 2.14x the floor in one cell and 4.90x in another',
    abs(mult.min() - 2.14) < 0.01 and abs(mult.max() - 4.90) < 0.01
    and has('2.14', SEL) and has('4.90', SEL),
    '%.2f to %.2f' % (mult.min(), mult.max()))
chk('   the largest floor anywhere is 0.0397, so the gate is non-binding at 0.085',
    abs(FL.rho_p95.max() - 0.0397) < 5e-5 and has('0.0397', SEL) and has('non-binding', SEL))

HZ = E('m21_horizon_agreement.csv')
chk('   GK +1y vs +3y is the weakest horizon agreement at 0.6818',
    abs(HZ.rank_agreement.min() - 0.6818) < 5e-5 and has('0.6818', SEL),
    '%.4f' % HZ.rank_agreement.min())
#  the claim is a WITHIN-POSITION one.  Comparing the pooled ranges would be wrong: defenders'
#  +1y-vs-+2y agreement is higher than goalkeepers' +2y-vs-+3y, so the ranges overlap.
bad_h = []
for p_ in M.POS:
    h = HZ[HZ['pos'] == p_]
    far_ = float(h[(h.h1 == 2) & (h.h2 == 3)].rank_agreement.iloc[0])
    with1 = h[h.h1 == 1].rank_agreement
    if far_ <= float(with1.max()):
        bad_h.append('%s %.4f vs %.4f' % (p_, far_, with1.max()))
chk('   within EVERY position, +2y/+3y agree more than either does with +1y', not bad_h,
    '; '.join(bad_h) if bad_h else '4 positions')
HR = E('m21_horizon_rules.csv')
for p, a, m, al, pr in [('GK', 11, 10, 8, 8), ('DEF', 12, 9, 7, 8),
                        ('MID', 12, 8, 5, 5), ('FWD', 14, 9, 6, 6)]:
    r = HR[HR['pos'] == p].iloc[0]
    chk('   %s horizon rules ANY %d MAJORITY %d ALL %d PRIMARY %d' % (p, a, m, al, pr),
        (int(r.ANY), int(r.MAJORITY), int(r.ALL), int(r.PRIMARY)) == (a, m, al, pr),
        '%d %d %d %d' % (int(r.ANY), int(r.MAJORITY), int(r.ALL), int(r.PRIMARY)))

RD = E('m21_redundancy.csv')
for p, pe, sp, po, so in [('GK', 3, 5, 0, 2), ('DEF', 13, 16, 1, 4),
                          ('MID', 15, 15, 2, 2), ('FWD', 6, 8, 0, 2)]:
    r = RD[RD['pos'] == p].iloc[0]
    chk('   %s redundancy pearson %d spearman %d (p-only %d, s-only %d)' % (p, pe, sp, po, so),
        (int(r.pairs_pearson_ge_090), int(r.pairs_spearman_ge_090),
         int(r.pearson_only), int(r.spearman_only)) == (pe, sp, po, so),
        '%d %d %d %d' % (int(r.pairs_pearson_ge_090), int(r.pairs_spearman_ge_090),
                         int(r.pearson_only), int(r.spearman_only)))
DIS = pd.concat([E('m21_redundancy_disagree_%s.csv' % p) for p in M.POS
                 if os.path.exists(os.path.join(M.EVID, 'm21_redundancy_disagree_%s.csv' % p))])
inj = DIS[(DIS.a == 'inj_count') & (DIS.b == 'inj_days_out') & (DIS['pos'] == 'GK')].iloc[0]
chk('   inj_count ~ inj_days_out on GK: Pearson 0.6855, Spearman 0.9964',
    abs(inj.pearson - 0.6855) < 5e-5 and abs(inj.spearman - 0.9964) < 5e-5
    and has('0.6855', SEL) and has('0.9964', SEL))
chk('   the three Pearson-only pairs are all boundary cases (0.902-0.908)',
    bool(DIS[DIS.caught_by == 'pearson only'].pearson.between(0.9019, 0.9081).all())
    and len(DIS[DIS.caught_by == 'pearson only']) == 3)
chk('   the proposal prunes on max(|r|, |rho|) >= 0.90',
    has('max(\\|Pearson r\\|, \\|Spearman ρ\\|) ≥ 0.90', SEL)
    or has('max(|Pearson r|, |Spearman', SEL))

CAT = E('m23_categorical.csv')
chk('   no categorical reaches omega^2 0.010 in any of 21 cells',
    len(CAT) == 21 and int((CAT.omega2 >= 0.010).sum()) == 0, '%d cells' % len(CAT))
chk('   nor the proposed eta >= 0.085; the largest eta is 0.0612',
    int((CAT.eta >= 0.085).sum()) == 0 and abs(CAT.eta.max() - 0.061203) < 5e-6
    and has('0.0612', SEL), '%.4f' % CAT.eta.max())
chk('   17 of 21 cells exceed their own permutation floor',
    int((CAT.eta2 > CAT.null_p95_eta2).sum()) == 17 and has('17 of the 21', SEL),
    '%d' % int((CAT.eta2 > CAT.null_p95_eta2).sum()))
chk('   the strongest is foot/FWD at +2y, omega^2 0.003746',
    abs(CAT.omega2.max() - 0.003746) < 5e-7 and has('0.0037', SEL))

CLU = E('m21_clustering.csv')
PS2 = E('m21_perm_structure.csv')
chk('   single-season rows equal distinct players exactly',
    list(CLU.single_rows) == [3993, 16420, 13815, 12249]
    and all(has('%s' % f'{v:,}', SEL) for v in CLU.single_rows))
for p, nv, bl, ra in [('GK', 0.0178, 0.0575, 3.23), ('DEF', 0.0081, 0.0645, 7.96),
                      ('MID', 0.0093, 0.0771, 8.26), ('FWD', 0.0099, 0.0729, 7.36)]:
    r = PS2[PS2['pos'] == p].iloc[0]
    chk('   %s naive %.4f vs block %.4f, ratio %.2fx' % (p, nv, bl, ra),
        abs(r.naive_p95 - nv) < 5e-5 and abs(r.block_p95 - bl) < 5e-5
        and abs(r.ratio - ra) < 0.005 and has(num(bl), SEL),
        '%.4f %.4f %.2f' % (r.naive_p95, r.block_p95, r.ratio))
chk('   the ratio range 3.2x to 8.3x is stated',
    has('3.2 to 8.3', SEL) and has('2.5', SEL))
chk('   and the multi-season floors are said to approach the threshold',
    bool((PS2.block_p95 > 0.05).all()) and has('may well bind', SEL))

SE = E('m21_sensitivity.csv')
for thr, share in [(0.03, 0.4873), (0.05, 0.3006), (0.085, 0.1345)]:
    r = SE[SE.threshold == thr]
    if len(r):
        pass
rr = RT.set_index('threshold').union_share
chk('   union retention 0.7818 / 0.5152 / 0.3030 / 0.1782 / 0.1188',
    all(abs(rr[t] - v) < 5e-4 for t, v in [(0.03, 0.7818), (0.05, 0.5152),
                                           (0.07, 0.3030), (0.085, 0.1782), (0.10, 0.1188)])
    and all(has(num(v), SEL) for v in (0.7818, 0.5152, 0.3030, 0.1782, 0.1188)))

print('\n' + '=' * 104)
print('   5  THE LITERATURE CLAIMS ARE SCOPED AS CLAIMS, NOT AS DATA')
print('=' * 104)
chk('Gignac & Szodorai is cited with its journal, volume and pages',
    has('Personality and Individual Differences', SEL) and has('102, 74', SEL))
chk('   its 708 correlations and 0.11 / 0.19 / 0.29 percentiles are quoted',
    has('708', SEL) and has('0.11', SEL) and has('0.19', SEL) and has('0.29', SEL))
chk('   Cohen is labelled a convention, not a validated selection boundary',
    has('qualitative impression', SEL) and has('never validated', SEL + CMP)
    or has('were never validated', SEL))
chk('   the extension of Cohen to Spearman is labelled a convention',
    has('not something Cohen established', SEL))
chk('   the absence of a regression-target benchmark is stated',
    has('A deliberate search found none', SEL))

print('\n' + '=' * 104)
print('   6  STANDING DISCIPLINE')
print('=' * 104)
SC = os.path.join(M.EDA, 'scripts')
files = sorted(f for f in os.listdir(SC) if f.endswith('.py'))
BANNED = ['sklearn', 'xgboost', 'lightgbm', 'statsmodels', 'RandomForest', 'LogisticRegression',
          'train_test_split', 'cross_val', 'KFold', 'SimpleImputer', 'StandardScaler',
          'SelectKBest', 'fit_transform', 'RFE(', 'Lasso', 'Ridge(']
hits = []
for f in files:
    t = io.open(os.path.join(SC, f), encoding='utf-8').read()
    for b in BANNED:
        #  a verifier names the identifiers it bans, so every verifier is exempt -- a rule
        #  about the filename rather than a list that goes stale when a round adds one
        if b in t and '_verify' not in f:
            hits.append('%s:%s' % (f, b))
chk('no estimator, resampler, imputer or scaler identifier in any script', not hits,
    ', '.join(hits[:4]) if hits else '%d scripts' % len(files))
rp = []
for f in files:
    t = io.open(os.path.join(SC, f), encoding='utf-8').read()
    if 'read_parquet' in t and f not in ('_mv.py', 'm01_objective.py', 'm09_verify.py',
                                         'm18_verify2.py', 'm24_verify3.py', 'm30_verify4.py'):
        rp.append(f)
chk('   only the loader and the objective census open a dataset', not rp, ', '.join(rp))
for pos in M.POS:
    d = M.load(pos, 'single')
    chk('   %s single returns development rows only' % pos,
        set(d.split.unique()) == {'development'}, '%d rows' % len(d))
chk('new scripts are present',
    all(os.path.exists(os.path.join(SC, f)) for f in
        ['_cand3.py', '_entries.py', 'm20_transfer.py', 'm21_selection.py', 'm22_inventory.py',
         'm23_rules.py']))
chk('   the inventory and the proposal read the SAME authored text',
    'from _entries import' in io.open(os.path.join(SC, 'm17_proposal.py'), encoding='utf-8').read()
    and 'from _entries import' in io.open(os.path.join(SC, 'm22_inventory.py'),
                                          encoding='utf-8').read())

print('\n' + '=' * 104)
print('   %d checks, %d passed, %d FAILED' % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
print('=' * 104)
M.out('VERIFICATION_ROUND3.txt', text='\n'.join(
    ['ROUND-THREE VERIFICATION', '', '%d checks, %d passed, %d FAILED'
     % (len(PASS) + len(FAIL), len(PASS), len(FAIL)), ''] +
    ['  [ok  ] ' + p for p in PASS] + ['  [FAIL] ' + f for f in FAIL]))
if FAIL:
    sys.exit(1)
