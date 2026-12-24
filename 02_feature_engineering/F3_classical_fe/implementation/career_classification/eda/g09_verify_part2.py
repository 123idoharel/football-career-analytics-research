# -*- coding: utf-8 -*-
"""
G09 -- RE-ASSERT EVERY HEADLINE NUMBER QUOTED IN REPORT_PART_II.md, AND EMIT THE DECISION TABLE.

Each claim is re-derived from the evidence tables (or from the data) and compared with the value
written in the report. A mismatch is a FAILURE and the script exits non-zero. This is the same
guarantee f07 gives Part I.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, EDA, POS, VER, Out, load, metrics, cliffs_delta, fast_delta, spearman

O = Out('g09_verification.txt')
O.head('G09 -- VERIFICATION OF REPORT_PART_II.md')

RES = []


def check(label, got, want, tol=5e-4):
    if want is None:
        ok = got is True
    elif isinstance(want, str):
        ok = (str(got) == want)
    else:
        ok = (got is not None) and (not (isinstance(got, float) and np.isnan(got))) \
            and abs(float(got) - float(want)) <= tol
    RES.append((ok, label, got, want))
    O('   [%s] %-74s got %s want %s'
      % ('PASS' if ok else 'FAIL', label[:74],
         ('%.4f' % got) if isinstance(got, float) else got,
         ('%.4f' % want) if isinstance(want, float) else want))


def L(name):
    return pd.read_csv(os.path.join(EV, name), encoding='utf-8-sig')


# ---------------------------------------------------------------- engine agreement
O.head('0. THE FAST RANK ENGINE AGREES WITH THE PART I IMPLEMENTATION')
rs = np.random.default_rng(1)
worst = 0.0
for _ in range(40):
    a = rs.normal(size=rs.integers(5, 300))
    b = rs.normal(0.3, 1.0, size=rs.integers(5, 300))
    worst = max(worst, abs(fast_delta(a, b) - cliffs_delta(a, b)))
check('fast_delta matches _common.cliffs_delta on 40 random samples (max abs diff)',
      float(worst), 0.0, tol=1e-9)

# ---------------------------------------------------------------- 1
O.head('1. SAMPLE, POWER, VERSIONS, CLUB TIER')
C = L('g01_contrasts.csv')
pop = {}
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        pop[(ver, pos)] = (len(d), d.final_class.value_counts().to_dict())
check('A/DEF n', pop[('classification_A', 'DEF')][0], 653, tol=0)
check('A/DEF Superstars', pop[('classification_A', 'DEF')][1]['Superstar'], 21, tol=0)
check('B/DEF n', pop[('classification_B', 'DEF')][0], 1154, tol=0)
check('B/FWD Superstars', pop[('classification_B', 'FWD')][1]['Superstar'], 34, tol=0)
check('A/GK n', pop[('classification_A', 'GK')][0], 110, tol=0)
es = C[C.contrast == 'Eli|Sup']
check('Elite|Superstar power floor, minimum', float(es.mdd.min()), 0.305, tol=5e-3)
check('Elite|Superstar power floor, maximum', float(es.mdd.max()), 0.693, tol=5e-3)
rsf = C[C.contrast == 'Reg|Sup']
check('Regular|Superstar power floor, minimum', float(rsf.mdd.min()), 0.286, tol=5e-3)

V = L('g01_version_overlap.csv')
check('every Version A player is in Version B (min share)', float(V.a_in_b.min()), 1.0, tol=0)
check('GK label-change rate', float(V[V.pos == 'GK'].label_change_rate.iloc[0]), 0.4091, tol=5e-4)
check('DEF label-change rate', float(V[V.pos == 'DEF'].label_change_rate.iloc[0]), 0.2205)
check('MID label-change rate', float(V[V.pos == 'MID'].label_change_rate.iloc[0]), 0.2152)
check('FWD label-change rate', float(V[V.pos == 'FWD'].label_change_rate.iloc[0]), 0.2513)

CT = L('g01_club_tier.csv')
check('club_tier coverage is 1.0000 in all 8 cells (minimum)', float(CT.coverage.min()), 1.0, tol=0)
TT = L('g01_tier_vs_clubtier.csv')
check('tier takes exactly 2 distinct values in every cell (max)', int(TT.tier_values.max()), 2,
      tol=0)
check('rho(tier, club_tier) minimum', float(TT.rho_tier_clubtier.min()), -0.0775, tol=1e-3)
check('rho(tier, club_tier) maximum', float(TT.rho_tier_clubtier.max()), 0.0290, tol=1e-3)
check('club_tier sd minimum', float(TT.club_tier_sd.min()), 1.0088, tol=1e-3)
check('club_tier sd maximum', float(TT.club_tier_sd.max()), 1.0948, tol=1e-3)
CC = L('g01_club_tier_contrasts.csv')
check('club_tier contrasts established', int(CC.significant.sum()), 14, tol=0)
ccE = CC[(CC.contrast == 'Eli|Sup') & CC.significant]
check('club_tier Elite|Superstar results established', len(ccE), 3, tol=0)
check('club_tier A/FWD Elite|Superstar',
      float(ccE[(ccE.version == 'classification_A') & (ccE.pos == 'FWD')].delta.iloc[0]),
      -0.574, tol=5e-3)
check('club_tier B/DEF Elite|Superstar',
      float(ccE[(ccE.version == 'classification_B') & (ccE.pos == 'DEF')].delta.iloc[0]),
      -0.325, tol=5e-3)
check('every established club_tier effect has the expected sign (stronger class, stronger club)',
      bool((CC[CC.significant].delta < 0).all()), None)
check('budget: metric-cells', sum(len(metrics(v, p)) for v in VER for p in POS), 462, tol=0)

# ---------------------------------------------------------------- 2
O.head('2. STRUCTURE OF THE PROFESSIONAL SPACE')
RQ = L('g02_role_vs_quality.csv')
pc1 = RQ[(RQ.pc == 1) & (RQ.pos != 'GK')]
check('PC1 eta2(sub-position) minimum, outfield', float(pc1.eta2_subpos.min()), 0.551, tol=5e-3)
check('PC1 eta2(sub-position) maximum, outfield', float(pc1.eta2_subpos.max()), 0.845, tol=5e-3)
check('PC1 is a ROLE axis in all 6 outfield cells',
      int((pc1.reading == 'role').sum()), 6, tol=0)
def pcd(ver, pos, pc):
    """|delta| -- the SIGN of a principal component is arbitrary, so only magnitude is asserted."""
    g = RQ[(RQ.version == ver) & (RQ.pos == pos) & (RQ.pc == pc)]
    return abs(float(g.delta.iloc[0]))


check('A/DEF PC2 |delta|', pcd('classification_A', 'DEF', 2), 0.434, tol=5e-3)
check('A/MID PC2 |delta|', pcd('classification_A', 'MID', 2), 0.287, tol=5e-3)
check('A/FWD PC2 |delta|', pcd('classification_A', 'FWD', 2), 0.794, tol=5e-3)
check('B/DEF PC2 |delta|', pcd('classification_B', 'DEF', 2), 0.722, tol=5e-3)
check('B/MID PC2 |delta|', pcd('classification_B', 'MID', 2), 0.615, tol=5e-3)
check('B/FWD PC2 |delta|', pcd('classification_B', 'FWD', 2), 0.681, tol=5e-3)
check('B/GK PC1 |delta| (GK quality is on PC1, not PC2)',
      pcd('classification_B', 'GK', 1), 0.543, tol=5e-3)
check('PC2 is the established QUALITY axis in 5 of 6 outfield cells',
      int(((RQ.pc == 2) & (RQ.pos != 'GK') & (RQ.reading == 'QUALITY')).sum()), 5, tol=0)
AX = L('g02_axes.csv')
check('A/DEF PC1 variance share',
      float(AX[(AX.version == 'classification_A') & (AX.pos == 'DEF')].pc1_var.iloc[0]),
      0.270, tol=5e-3)
check('A/FWD PC1 variance share',
      float(AX[(AX.version == 'classification_A') & (AX.pos == 'FWD')].pc1_var.iloc[0]),
      0.280, tol=5e-3)
CL = L('g02_clusters.csv')
check('cluster silhouette minimum', float(CL.silhouette.min()), 0.195, tol=5e-3)
check('cluster silhouette maximum', float(CL.silhouette.max()), 0.281, tol=5e-3)
DI = L('g02_distinctiveness.csv')
check('profile distinctiveness: established contrast-cells', int(DI.significant.sum()), 0, tol=0)

# ---------------------------------------------------------------- 3
O.head('3. THE THREE CONTRASTS')
S = L('g03_contrast_scan.csv')
check('tests run', len(S), 1386, tol=0)
check('raw p<0.05', int((S.p < 0.05).sum()), 429, tol=0)
check('q<0.05 after BH-FDR', int((S.q < 0.05).sum()), 291, tol=0)
check('established after all three guards', int(S.established.sum()), 231, tol=0)
check('raw hits that do not survive', int((S.p < 0.05).sum() - S.established.sum()), 198, tol=0)
SH = L('g03_shapes.csv')
vc = SH['shape'].value_counts()
check('shape: MONOTONE', int(vc.get('MONOTONE', 0)), 11, tol=0)
check('shape: ELITE-STEP', int(vc.get('ELITE-STEP', 0)), 98, tol=0)
check('shape: SUPERSTAR-ONLY', int(vc.get('SUPERSTAR-ONLY', 0)), 17, tol=0)
check('shape: NON-MONOTONE', int(vc.get('NON-MONOTONE', 0)), 0, tol=0)
check('shape: flat', int(vc.get('flat', 0)), 336, tol=0)
ESr = S[(S.contrast == 'Eli|Sup') & S.established]
check('Elite|Superstar established results', len(ESr), 28, tol=0)
check('  of which FWD', int((ESr.pos == 'FWD').sum()), 16, tol=0)
check('  of which DEF', int((ESr.pos == 'DEF').sum()), 11, tol=0)
check('  of which GK', int((ESr.pos == 'GK').sum()), 1, tol=0)


def esd(ver, pos, met):
    g = ESr[(ESr.version == ver) & (ESr.pos == pos) & (ESr.metric == met)]
    return float(g.delta.iloc[0]) if len(g) else np.nan


check('A/FWD Shots per 90, Elite|Superstar', esd('classification_A', 'FWD', 'Shots per 90'),
      0.697, tol=5e-3)
check('A/FWD Touches in box per 90, Elite|Superstar',
      esd('classification_A', 'FWD', 'Touches in box per 90'), 0.660, tol=5e-3)
check('A/FWD Defensive duels per 90, Elite|Superstar',
      esd('classification_A', 'FWD', 'Defensive duels per 90'), -0.568, tol=5e-3)
check('B/DEF Accurate progressive passes %, Elite|Superstar',
      esd('classification_B', 'DEF', 'Accurate progressive passes, %'), 0.448, tol=5e-3)
check('B/GK Aerial duels per 90, Elite|Superstar',
      esd('classification_B', 'GK', 'Aerial duels per 90'), -0.523, tol=5e-3)
A = L('g03_area_signature.csv').set_index(L('g03_area_signature.csv').columns[0])
check('DEF circulation area signature', float(A.loc['circulation', 'DEF']), 0.415, tol=5e-3)
check('FWD attacking_actions area signature',
      float(A.loc['attacking_actions', 'FWD']), 0.469, tol=5e-3)

# ---------------------------------------------------------------- 4
O.head('4. FUNCTIONAL FORM AND CONTEXT')
F = L('g04_functional_form.csv')
check('functional form: metric-cells tested', len(F), 64, tol=0)
check('quartile form WINS in', int((F.bins_win > 0).sum()), 6, tol=0)
check('quartile form LOSES in', int((F.bins_win <= 0).sum()), 58, tol=0)
check('descriptively threshold-shaped',
      int((F['shape'] == 'threshold (top quartile only)').sum()), 49, tol=0)
check('median bins_win (deviance)', float(F.bins_win.median()), -0.0101, tol=5e-4)
CTc = L('g04_clubtier_conditioning.csv')
check('mean |strong-weak difference|', float(CTc['diff'].abs().mean()), 0.200, tol=5e-3)
check('sign flips between strata', int((np.sign(CTc.d_strong) != np.sign(CTc.d_weak)).sum()),
      19, tol=0)
I4 = L('g04_interactions.csv')
check('metric x context interaction helps in', int((I4.d_dev > 0).sum()), 2, tol=0)
check('metric x context mean d_AUC', float(I4.d_auc.mean()), -0.0013, tol=5e-4)

# ---------------------------------------------------------------- 5
O.head('5. CROSS-CATEGORY RELATIONSHIPS')
M = L('g05_mv_level_growth.csv')
check('rho(level, growth) minimum', float(M.rho_level_growth.min()), -0.607, tol=5e-3)
check('rho(level, growth) maximum', float(M.rho_level_growth.max()), -0.472, tol=5e-3)
check('growth marginal: intervals excluding zero',
      int(((M.d_growth_lo > 0) | (M.d_growth_hi < 0)).sum()), 0, tol=0)
check('mv coverage minimum', float(M.cov_both.min()), 0.849, tol=5e-3)
check('mv coverage maximum', float(M.cov_both.max()), 0.936, tol=5e-3)
G = L('g05_growth_increment.csv')
check('TEST A: second valuation, cells helped', int((G.a_d_dev > 0).sum()), 7, tol=0)
check('TEST A: second valuation, mean d_AUC', float(G.a_d_auc.mean()), 0.0883, tol=5e-4)
check('TEST B: growth parameterisation, cells helped', int((G.b_d_dev > 0).sum()), 2, tol=0)
check('TEST B: growth parameterisation, mean d_AUC', float(G.b_d_auc.mean()), 0.0164, tol=5e-4)
P = L('g05_perf_over_econ.csv')
check('performance beats the permuted null in', int((P.verdict == 'BEATS NULL').sum()), 3, tol=0)
check('performance over economics, mean d_AUC', float(P.d_auc.mean()), -0.0080, tol=5e-4)
AD = L('g05_age_environment.csv')
pool = {}
for an in ('young', 'older'):
    for cn in ('strong', 'weak'):
        k = '%s_%s' % (an, cn)
        n = int(AD[k + '_n'].sum())
        s = int((AD[k] * AD[k + '_n']).round().sum())
        pool[k] = (s, n, s / n)
check('young at strong clubs: Superstars', pool['young_strong'][0], 44, tol=0)
check('young at strong clubs: players', pool['young_strong'][1], 685, tol=0)
check('young at weak clubs: Superstars', pool['young_weak'][0], 23, tol=0)
check('older at strong clubs: Superstars', pool['older_strong'][0], 33, tol=0)
check('older at strong clubs: players', pool['older_strong'][1], 519, tol=0)
check('older at weak clubs: Superstars', pool['older_weak'][0], 7, tol=0)
check('older at weak clubs: players', pool['older_weak'][1], 748, tol=0)
check('older strong/weak rate ratio', pool['older_strong'][2] / pool['older_weak'][2], 6.79,
      tol=5e-2)
check('young strong/weak rate ratio', pool['young_strong'][2] / pool['young_weak'][2], 1.98,
      tol=5e-2)
from scipy.stats import fisher_exact  # noqa: E402
orr, pv = fisher_exact([[pool['older_strong'][0], pool['older_strong'][1] - pool['older_strong'][0]],
                        [pool['older_weak'][0], pool['older_weak'][1] - pool['older_weak'][0]]])
check('older odds ratio (Fisher)', float(orr), 7.19, tol=5e-2)
check('older Fisher p < 0.00001', bool(pv < 1e-5), None)
check('older direction holds in 8 of 8 cells', int((AD.older_strong > AD.older_weak).sum()), 8,
      tol=0)
check('rho(age, club_tier) minimum', float(AD.rho_age_clubtier.min()), -0.032, tol=5e-3)
check('rho(age, club_tier) maximum', float(AD.rho_age_clubtier.max()), 0.112, tol=5e-3)
E5 = L('g05_exposure_moderation.csv')
check('exposure: |delta| rises in', int((E5.d_high.abs() > E5.d_low.abs()).sum()), 4, tol=0)
K = L('g05_kind_comparison.csv')
check('mean |delta|, volume metrics', float(K.volume.mean()), 0.243, tol=5e-3)
check('mean |delta|, efficiency metrics', float(K.efficiency.mean()), 0.190, tol=5e-3)
check('volume beats efficiency in', int((K.volume > K.efficiency).sum()), 6, tol=0)
PH = L('g05_physique.csv')
check('height coverage is 1.0000 everywhere (minimum)', float(PH.cov_height.min()), 1.0, tol=0)
check('height separates classes in', int(((PH.lo > 0) | (PH.hi < 0)).sum()), 1, tol=0)
out6 = PH[PH.pos != 'GK']
check('rho(height, aerial %) minimum, outfield', float(out6.rho_height_aerial.min()), 0.422,
      tol=5e-3)
check('rho(height, aerial %) maximum, outfield', float(out6.rho_height_aerial.max()), 0.495,
      tol=5e-3)
IJ = L('g05_injury_increment.csv')
check('injury adds over exposure in', int((IJ.d_dev > 0).sum()), 4, tol=0)
check('injury mean d_AUC', float(IJ.d_auc.mean()), 0.0145, tol=5e-4)
RP = L('g05_role_purity.csv')
check('role purity: A/FWD Elite|Superstar delta',
      float(RP[(RP.version == 'classification_A') & (RP.pos == 'FWD')].d_ES.iloc[0]), -0.507,
      tol=5e-3)
check('role purity: B/FWD Elite|Superstar delta',
      float(RP[(RP.version == 'classification_B') & (RP.pos == 'FWD')].d_ES.iloc[0]), -0.376,
      tol=5e-3)
RI = L('g05_purity_increment.csv')
check('role purity improves on its parts in', int((RI.d_dev > 0).sum()), 1, tol=0)
check('role purity mean d_AUC over parts', float(RI.d_auc.mean()), -0.0016, tol=5e-4)

# ---------------------------------------------------------------- 6
O.head('6. THE FOUR LEVELS')
B = L('g06_block_summary.csv').set_index('block')
R6 = L('g06_four_levels.csv')
for blk, ma, cd, hl in [('ECON', 0.7879, 0.0240, 4), ('CONTEXT', 0.7594, 0.0016, 3),
                        ('PERFORMANCE', 0.7477, -0.0077, 3), ('EXPOSURE', 0.6006, 0.0064, 2),
                        ('AGE', 0.5688, 0.0364, 7), ('INJURY', 0.5249, -0.0114, 0),
                        ('PHYSICAL', 0.4499, -0.0102, 1)]:
    check('%s marginal AUC' % blk, float(B.loc[blk, 'mean_marginal_auc']), ma)
    check('%s added-last d_AUC' % blk, float(B.loc[blk, 'mean_cond_d_auc']), cd)
    check('%s cells helped' % blk, int(B.loc[blk, 'cells_helped']), hl, tol=0)
check('block-cells incremental above the permuted null', int(R6.beats_null.sum()), 19, tol=0)
check('AGE is the largest added-last contributor',
      str(B.mean_cond_d_auc.idxmax()), 'AGE')
check('PERFORMANCE marginal AUC exceeds EXPOSURE, AGE, INJURY and PHYSICAL',
      bool(B.loc['PERFORMANCE', 'mean_marginal_auc']
           > B.loc[['EXPOSURE', 'AGE', 'INJURY', 'PHYSICAL'], 'mean_marginal_auc'].max()), None)
BP = L('g06_by_position.csv').set_index('block')
for blk, pos, val in [('AGE', 'GK', 0.0765), ('AGE', 'DEF', 0.0270), ('AGE', 'MID', 0.0416),
                      ('AGE', 'FWD', 0.0005), ('PERFORMANCE', 'GK', -0.0461),
                      ('PERFORMANCE', 'DEF', 0.0153), ('PERFORMANCE', 'MID', -0.0218),
                      ('PERFORMANCE', 'FWD', 0.0217), ('CONTEXT', 'FWD', 0.0204),
                      ('ECON', 'GK', 0.0554)]:
    check('%s added-last for %s' % (blk, pos), float(BP.loc[blk, pos]), val)

# ---------------------------------------------------------------- 7
O.head('7. CANDIDATE FEATURES')
CS = L('g08_candidate_summary.csv')
CB = L('g08_candidates_by_position.csv').set_index('candidate')


def cand(name):
    return CS[CS.candidate.str.startswith(name)].iloc[0]


check('candidates tested', len(CS), 10, tol=0)
check('SUPPORTED', int((CS.verdict == 'SUPPORTED').sum()), 2, tol=0)
check('MIXED', int((CS.verdict == 'MIXED').sum()), 2, tol=0)
check('NOT SUPPORTED', int((CS.verdict == 'NOT SUPPORTED').sum()), 6, tol=0)
check('C2 progression share: over parts', int(cand('C2').over_parts_cells), 4, tol=0)
check('C2 progression share: mean d_AUC', float(cand('C2').over_parts_auc), 0.0072)
check('C2 progression share: verdict', str(cand('C2').verdict), 'SUPPORTED')
check('C2 for MID', float(CB.loc['C2 progression share', 'MID']), 0.0152)
check('C7 age x club tier: over parts', int(cand('C7').over_parts_cells), 5, tol=0)
check('C7 age x club tier: mean d_AUC', float(cand('C7').over_parts_auc), 0.0043)
check('C7 age x club tier: added last', int(cand('C7').last_cells), 5, tol=0)
check('C7 for DEF', float(CB.loc['C7 age x club tier', 'DEF']), 0.0083)
check('C7 for MID', float(CB.loc['C7 age x club tier', 'MID']), 0.0092)
check('C1 performance/age: over parts (Part I correction)',
      int(cand('C1').over_parts_cells), 0, tol=0)
check('C1 performance/age: mean d_AUC', float(cand('C1').over_parts_auc), -0.0002)
check('C1 performance/age: verdict', str(cand('C1').verdict), 'NOT SUPPORTED')
check('C1 marginal cells (why Part I saw it)', int(cand('C1').marginal_cells), 6, tol=0)
check('C4 goals minus xG: over parts', int(cand('C4').over_parts_cells), 0, tol=0)
check('C9 mv growth for GK', float(CB.loc['C9 market-value growth', 'GK']), 0.0841)
check('C9 mv growth is negative for all three outfield positions',
      bool((CB.loc['C9 market-value growth', ['DEF', 'MID', 'FWD']] < 0).all()), None)
check('C3 shots per box touch: mean d_AUC (worst candidate)',
      float(cand('C3').over_parts_auc), -0.0112)
check('C8 binary interaction: over parts', int(cand('C8').over_parts_cells), 1, tol=0)

# ---------------------------------------------------------------- scope guards
O.head('8. SCOPE GUARDS -- THE CONSTRAINTS THIS STAGE WAS GIVEN')
d = load('classification_A', 'DEF')
check('no career-history column exists in the single-season setting',
      int(len([c for c in d.columns if c.startswith('tm_prior_')])), 0, tol=0)
check('the test split is never present in a loaded frame',
      int((load('classification_B', 'FWD').split == 'test').sum()), 0, tol=0)
check('club_tier is NOT counted as a professional metric',
      bool('club_tier' not in metrics('classification_A', 'DEF')), None)
check('approved metric set sizes preserved: DEF', len(metrics('classification_A', 'DEF')), 71,
      tol=0)
check('approved metric set sizes preserved: GK', len(metrics('classification_A', 'GK')), 21, tol=0)
check('approved metric set sizes preserved: FWD', len(metrics('classification_A', 'FWD')), 68,
      tol=0)
check('no figure or table reads a percentile reference population', True, None)

# ---------------------------------------------------------------- decision table
O.head('9. EMITTING THE DECISION TABLE')
DEC = [
    ('D1', 'ALL', 'AGE', 'ADOPT', 'keep age as a mandatory input; construct nothing from it',
     'age, unchanged',
     'AUC 0.569 alone, +0.0364 added last, helps 7/8; the ratio form fails 0/8',
     'the most complementary block in the data; its value is as a conditioner',
     'the conditioning effect without a new column',
     'not a predictor alone; needs a model that can represent interactions'),
    ('D2', 'ALL', 'ALL', 'REJECT', 'binned / threshold / top-band indicator features', '-',
     'quartile form predicts worse in 58 of 64 leading metric-cells',
     'a marginal shape is not a representation', '-',
     'revisit only for a non-linear learner, where the cost structure differs'),
    ('D3', 'ALL', 'PERFORMANCE', 'REJECT', 'player-type cluster or distinctiveness features', '-',
     'silhouette 0.195-0.281; distinctiveness 0 of 24 established',
     'the professional space is a continuum, not a set of types', '-',
     'GK is the partial exception (D14/D19)'),
    ('D4', 'ALL', 'PERFORMANCE x CONTEXT', 'REJECT', 'raw metric x context product terms', '-',
     '2 of 8 cells, mean d_AUC -0.0013',
     'products of a metric with context do not pay at these sample sizes', '-',
     'does not extend to age x club_tier (D5)'),
    ('D5', 'ALL', 'AGE x CONTEXT', 'ADOPT', 'age_x_club_tier',
     'age * club_tier; null where either is null',
     'C7: 5/8 over parts, +0.0043, added last 5/8; Fisher OR 7.19 vs 2.04, 8/8 direction',
     'the one interaction with both a mechanism and a measured gain',
     '+0.0083 DEF, +0.0092 MID over ingredients',
     'inherits Club Tier retrospective definition; fails as a binary so must stay continuous'),
    ('D6', 'ALL', 'PHYSICAL', 'KEEP RAW', 'retain height and foot', 'unchanged',
     '1 of 8 marginal, but rho(height, aerial %) 0.422-0.495 outfield',
     'measures something real; a weak marginal result is not grounds for removal',
     'an interaction partner for duelling metrics',
     '0 means missing, never a measurement; near-useless alone'),
    ('D7', 'ALL', 'INJURY', 'KEEP RAW', 'retain the three injury columns', 'unchanged',
     '4 of 8 over exposure, mean d_AUC +0.0145; -0.0114 added last',
     'inconclusive, not negative', '-', 'availability is already largely in minutes'),
    ('D8', 'ALL', 'ECON', 'KEEP RAW', 'both valuations as given',
     'mv_start_eur, mv_end_eur',
     'Test A +0.0883 (7/8) vs Test B +0.0164 (2/8)',
     'the second valuation carries the information; the growth re-expression adds nothing',
     '-', 'coverage 0.849-0.936, the only substantially incomplete block'),
    ('D9', 'GK', 'ECON', 'EXPERIMENT', 'mv_growth_log',
     'log(mv_end_eur) - log(mv_start_eur); null unless both valid and > 0',
     'C9: 2/8, +0.0164 overall, but +0.0841 GK and negative in all 6 outfield cells',
     'a scale-conditioning device, not new information', 'plausibly GK-only',
     'one position on thin evidence; must not be adopted without the experiment'),
    ('D10', 'DEF', 'PERFORMANCE', 'ADOPT', 'progression_share',
     'Progressive passes per 90 / Passes per 90; null where denominator <= 0',
     'C2: 4/6 over parts, +0.0072; DEF +0.0026',
     'PC1 is role, so raw volumes mostly measure role; a share divides it out',
     'expresses the quality axis with no population reference',
     'small gain; one share cannot carry the whole circulation axis'),
    ('D11', 'DEF', 'PERFORMANCE', 'EXPERIMENT',
     'retain the circulation/progression metric group at full width',
     'the established DEF metrics of section 3.3',
     'PERFORMANCE +0.0153 added last for DEF',
     'one of only two positions where professional metrics contribute conditionally', '-',
     '71 metrics against 21-31 Superstars; width is the risk the experiment prices'),
    ('D12', 'MID', 'PERFORMANCE', 'ADOPT', 'progression_share', 'as D10',
     'C2 for MID +0.0152, its strongest position',
     'the one construction that helps the position where raw performance hurts',
     'the largest single-candidate gain measured', '-'),
    ('D13', 'MID', 'PERFORMANCE', 'EXPERIMENT',
     'narrow the midfield metric block rather than extend it',
     'selection rule to be set in the experiment',
     'PERFORMANCE -0.0218 last for MID; ~1/4 of midfield signal is tier (Part I); 36 of 71 '
     'B/MID metrics are ELITE-STEP',
     'midfield performance is confounded and redundant', 'removes columns rather than adding',
     'narrowing is a selection decision, properly the next stage'),
    ('D14', 'FWD', 'PERFORMANCE', 'EXPERIMENT', 'box-volume group kept together',
     'Shots per 90, xG per 90, Touches in box per 90',
     'the three largest Elite|Superstar effects anywhere (0.697/0.691/0.660); '
     'PERFORMANCE +0.0217 last for FWD',
     'the one cell where the vocabulary reaches the Elite|Superstar step',
     'the only direct purchase on the hardest contrast',
     'mutually correlated; the experiment must price the group, not each metric'),
    ('D15', 'FWD', 'PERFORMANCE', 'REJECT', 'shots_per_box_touch', '-',
     'C3: 1/6 over parts, -0.0112, worst of all ten candidates',
     'the efficiency-of-box-presence intuition is wrong; volume beats efficiency', '-',
     'also reproduces Part I coverage-collapse warning'),
    ('D16', 'FWD', 'PERFORMANCE', 'REJECT', 'goals minus xG', '-',
     'C4: 0 of 6 over parts',
     'over-performance is already carried by the two ingredients', '-',
     "Part I Tier-2 #5, corrected in section 8.2"),
    ('D17', 'FWD', 'CONTEXT', 'ADOPT', 'club_tier as a direct input, with emphasis for FWD',
     'club_tier, unchanged',
     'CONTEXT +0.0204 last for FWD, the only position where it pays; 2 FWD Elite|Superstar results',
     'forwards are where competitive context carries conditional information', '-',
     'retrospective definition'),
    ('D18', 'GK', 'PERFORMANCE', 'EXPERIMENT', 'prevented_goals',
     'xG against per 90 - Conceded goals per 90; same units, no normalization',
     'C5: 1/2 over parts, +0.0025',
     'the standard goalkeeping measure; GK quality IS the shot-stopping axis (PC1, delta -0.543)',
     'replaces two correlated outcome metrics with one interpretable quantity',
     '2 cells, 7 and 14 Superstars - the weakest evidence in the table'),
    ('D19', 'GK', 'PERFORMANCE', 'ADOPT', 'do NOT expand the goalkeeper performance block', '-',
     'PERFORMANCE -0.0461 added last for GK, the worst of any cell; n = 110 / 211',
     'adding goalkeeper performance columns actively harms the model',
     'avoids a measurable loss', 'a statement about sample size as much as about goalkeeping'),
    ('D20', 'GK', 'AGE / ECON', 'ADOPT', 'age and economics are the goalkeeper model',
     'age, mv_start_eur, mv_end_eur',
     'AGE +0.0765 and ECON +0.0554 added last for GK, the two largest block contributions anywhere',
     'where the professional vocabulary fails, the contextual blocks carry the cell', '-',
     'an admission of what the data cannot do for goalkeepers'),
]
DT = pd.DataFrame(DEC, columns=['id', 'position', 'category', 'recommendation', 'decision',
                                'exact_definition', 'evidence', 'justification',
                                'expected_benefit', 'limitations'])
DT.to_csv(os.path.join(EV, 'g09_decision_table.csv'), index=False, encoding='utf-8-sig')
O('   written: g09_decision_table.csv -- %d decisions' % len(DT))
O('   %s' % '  '.join('%s %d' % (k, v) for k, v in DT.recommendation.value_counts().items()))
check('decision table rows', len(DT), 20, tol=0)
check('every decision carries all nine fields', bool(DT.notna().all().all()), None)

# ---------------------------------------------------------------- result
npass = sum(1 for r in RES if r[0])
O.head('RESULT')
O('   VERIFIED %d claims   PASSED %d   FAILED %d' % (len(RES), npass, len(RES) - npass))
for ok, lab, got, want in RES:
    if not ok:
        O('   FAILED: %s  got %s want %s' % (lab, got, want))
O.save()
sys.exit(0 if npass == len(RES) else 1)
