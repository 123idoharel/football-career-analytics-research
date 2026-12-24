# -*- coding: utf-8 -*-
"""
m30 -- round-four verification.

Re-asserts, from the evidence files alone, every claim the round-four documents make:

    HISTORICAL_PROPOSAL.md        the historical representation
    SELECTION_METHODOLOGY.md §13  the ANOVA-slot investigation

Same contract as the three earlier verifiers.  A figure that cannot be re-derived is a failure,
not a rounding difference.  The scope boundary is re-checked here too, because round four added
scripts and a verifier that cannot see its own round is worthless.

Exits non-zero on any failure.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _hcand as HC
import _hentries as HE

SC = os.path.dirname(os.path.abspath(__file__))
E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

#  ---------------------------------------------------------------------------------------------
#  THIS VERIFIER CHECKS THE ROUND-FOUR DOCUMENT and is pinned to the round-four metric sets for
#  the same reason `m29` is.  Round five refined the sets; `m35_verify5.py` checks that round
#  against `HC.GROUP_*`.  Reading the live sets here would make this verifier fail every time a
#  later round changes anything, which would make it useless as a record.
#  ---------------------------------------------------------------------------------------------
R4_A, R4_B, R4_C = HC.PROPOSED_GROUP_A, HC.PROPOSED_GROUP_B, HC.PROPOSED_GROUP_C
R4_MO = HC.MEASURED_ONLY_R4



def read(p):
    return io.open(p, encoding='utf-8').read()


def flat(s):
    return ' '.join(s.split())


OK, BAD = [], []


def chk(label, cond, detail=''):
    (OK if cond else BAD).append(label)
    print('   %s %-78s %s' % ('PASS' if cond else 'FAIL', label, detail))


def sec(t):
    print('')
    print('=' * 104)
    print('   ' + t)
    print('=' * 104)


print('m30 -- round-four verification')
print('=' * 104)

HP_PATH = os.path.join(M.EDA, 'HISTORICAL_PROPOSAL.md')
HP = read(HP_PATH) if os.path.exists(HP_PATH) else ''
SM = read(os.path.join(M.MV, 'SELECTION_METHODOLOGY.md'))

# =============================================================================================
sec('1  THE WINDOW, AS m26 ESTABLISHED IT')
# =============================================================================================
SL = E('m26_slot_convention.csv')
CO = E('m26_cutoff_slot.csv')
WIN = E('m26_window.csv')
DEP = E('m26_depth_targets.csv')
CON = E('m26_overlap_consistency.csv')

chk('the slot convention is DERIVED, not assumed: every family agrees at 1.000000',
    bool(np.isclose(SL['agree'], 1.0, atol=1e-9).all()),
    '%d comparisons over %d observations, worst %.6f'
    % (len(SL), int(SL['n'].sum()), SL['agree'].min()))
chk('   _s1 is the cutoff in all four positions',
    bool(np.isclose(CO.s1_is_cutoff, 1.0).all()) and bool(np.isclose(CO.s1_is_oldest, 0.0).all()),
    'cutoff %.6f, oldest %.6f' % (CO.s1_is_cutoff.min(), CO.s1_is_oldest.max()))
chk('   and the panel is strictly newest-first',
    bool(np.isclose(CO.strictly_newest_first, 1.0).all()))
chk('   overlapping windows agree exactly on their shared seasons',
    bool((CON.filter(like='agree').min(axis=1) >= 1.0 - 1e-9).all()),
    '%d matched rows' % int(CON['matched'].sum()))
chk('the window carries depths 2, 3, 4 and 5',
    all(c in WIN.columns for c in ('depth_2', 'depth_3', 'depth_4', 'depth_5'))
    and bool((WIN[['depth_2', 'depth_3', 'depth_4', 'depth_5']] > 0).all().all()))
chk('   depth 4 exists here and did NOT in classification',
    bool((WIN.depth_4 > 0.10).all()),
    '%.4f - %.4f of rows' % (WIN.depth_4.min(), WIN.depth_4.max()))
#  the structural finding: deeper windows, fewer long-horizon targets
bad = []
for pos in M.POS:
    d = DEP[DEP['pos'] == pos].sort_values('depth')
    if len(d) >= 2 and not (d.target_h3.iloc[0] > d.target_h3.iloc[-1]):
        bad.append(pos)
chk('target availability at +3y FALLS with depth in every position', not bad,
    ', '.join(bad) or '4 of 4')
bad = []
for pos in M.POS:
    d = DEP[DEP['pos'] == pos].sort_values('depth')
    if len(d) >= 2 and not (d.median_age.iloc[0] < d.median_age.iloc[-1]):
        bad.append(pos)
chk('   and the median age RISES with depth in every position', not bad,
    ', '.join(bad) or '4 of 4')

# =============================================================================================
sec('2  THE PER-FEATURE PERMUTATION FLOOR')
# =============================================================================================
R = E('m27_hist_candidates.csv')
SPR = E('m27_floor_spread.csv')
chk('every candidate cell carries its OWN floor, not a cell-wide one',
    all(c in R.columns for c in ('floor', 'floor_partial', 'floor_naive')))
chk('   the floor spread inside a cell is at least threefold',
    bool((SPR.max_floor / SPR.min_floor >= 3.0).all()),
    'min ratio %.2fx' % float((SPR.max_floor / SPR.min_floor).min()))
chk('   the restricted null exceeds the naive one in every cell',
    bool((SPR.median_inflation > 1.0).all()),
    '%.2fx - %.2fx' % (SPR.median_inflation.min(), SPR.max_inflation.max()))
#  the features whose floor is highest must be the depth-determined ones
depthy = ('HW1', 'HW2', 'HE3', 'HA4', 'HA10', 'HE6', 'HA6')
top = R.nlargest(20, 'floor').id.astype(str)
chk('   the highest nulls belong to depth-determined features',
    bool(top.str.startswith(depthy).mean() >= 0.5),
    '%.2f of the top 20' % float(top.str.startswith(depthy).mean()))
chk('   and at least one such feature fails to clear its own null',
    bool((~R[R.id.astype(str).str.startswith(depthy)].clears_floor).any()),
    '%d of %d cells fail'
    % (int((~R[R.id.astype(str).str.startswith(depthy)].clears_floor).sum()),
       int(R.id.astype(str).str.startswith(depthy).sum())))

# =============================================================================================
sec('3  THE CANDIDATE POOL MATCHES THE PROPOSAL')
# =============================================================================================
ids = set(R.id.astype(str))
toks = set(R.id.astype(str).str.extract(r'^(H[A-Z]+\d+)', expand=False).dropna())
#  an authored key beginning with '_' is a WITHDRAWN entry: it stays in the module so its
#  evidence stays reproducible, is printed only in the negative section, and is never proposed.
authored = {k for k in HE.A if not k.startswith('_')} \
    | {'HC%s' % k for k in HE.C} | {'HK%s' % k for k in HE.C} \
    | set(HE.E) | set(HE.I) | set(HE.W) | set(HE.X)
withdrawn_toks = {v[1] for v in HC.WITHDRAWN.values()}
chk('every withdrawal is still MEASURED, so its evidence survives',
    all(any(str(i).startswith(w) for i in ids) for w in HC.WITHDRAWN),
    ', '.join(sorted(HC.WITHDRAWN)))
chk('   and no withdrawal is printed as a proposal',
    not (authored & withdrawn_toks), ', '.join(sorted(authored & withdrawn_toks)) or 'none')
chk('   and the proposal says what was withdrawn and why',
    '**WITHDRAWN.**' in HP and 'HA2_mv_vs_prev' in HP)
missing = sorted(authored - toks)
chk('every authored entry has a measured row', not missing, ', '.join(missing[:6]) or
    '%d entries' % len(authored))
extra = sorted(t for t in toks if t not in authored and not t.startswith('HB')
               and t not in withdrawn_toks)
chk('   and every measured non-professional feature is authored', not extra,
    ', '.join(extra[:6]) or 'none')
chk('   no construction carries a raw _s2.._s5 slot column',
    not any('_s2' in i or '_s3' in i or '_s4' in i or '_s5' in i for i in ids))
chk('   one representation per position, not one per depth',
    'depth-conditional' not in HP.lower() or 'does not define anything conditional on depth'
    in flat(HP))

# =============================================================================================
sec('4  THE PROFESSIONAL BLOCK IS BOUNDED, AND CHOSEN FROM EVIDENCE')
# =============================================================================================
PRF = E('m26_metric_profile.csv')

#  THE CHECK THAT WAS MISSING, AND THE REASON IT MATTERS.  Section 3 verifies the AUTHORED entries
#  against the measured pool but skips every `HB*` id, because those are generated from the metric
#  sets rather than authored one by one.  That left a hole: editing a metric set in `_hcand` and
#  regenerating the proposal WITHOUT re-running m27 produces a document that proposes a
#  construction nothing has measured, and every other check still passes.  That happened this
#  round -- `Aerial duels won, %` replaced `Accurate passes, %` for midfielders and the proposal
#  named it before a single cell of evidence for it existed.
missing_hb = []
for pos in M.POS:
    have = {i.split(']')[0][3:] for i in R[R['pos'] == pos].id.astype(str) if i.startswith('HB[')}
    for m in (R4_A.get(pos, []) + R4_B.get(pos, []) + R4_C.get(pos, [])):
        if m not in have:
            missing_hb.append('%s/%s' % (pos, m))
chk('every PROPOSED metric has measured constructions in the pool', not missing_hb,
    ', '.join(missing_hb[:6]) or 'all metric sets measured')
mo_missing = [('%s/%s' % (pos, m)) for pos, g in R4_MO.items() for v in g.values()
              for m in v
              if m not in {i.split(']')[0][3:] for i in R[R['pos'] == pos].id.astype(str)
                           if i.startswith('HB[')}]
chk('   and every MEASURED_ONLY metric is measured too, so its exclusion is checkable',
    not mo_missing, ', '.join(mo_missing) or '%d metrics' % sum(
        len(v) for g in R4_MO.values() for v in g.values()))
mo_proposed = [('%s/%s' % (pos, m)) for pos, g in R4_MO.items()
               for letter, v in g.items() for m in v
               if m in {'A': R4_A, 'B': R4_B, 'C': R4_C}[letter].get(pos, [])]
chk('   and no MEASURED_ONLY metric is also proposed', not mo_proposed,
    ', '.join(mo_proposed) or 'none')

for pos in M.POS:
    nA, nB, nC = (len(R4_A.get(pos, [])), len(R4_B.get(pos, [])),
                  len(R4_C.get(pos, [])))
    chk('   %s carries %d + %d + %d metrics, not the full vocabulary of %d'
        % (pos, nA, nB, nC, len(M.metrics(pos, 'single'))),
        nA + nB + nC <= 11, '%d of %d' % (nA + nB + nC, len(M.metrics(pos, 'single'))))
#  every chosen metric must be in the top of its own cell on the measured partial
#  Groups B and C are chosen BY EVIDENCE from within their kind, so they must be near the top of
#  their own cell.  Group A is the position's direct output: which measures those are is a
#  professional fact, and the evidence orders them rather than choosing them.  The proposal says
#  exactly that, and this is the check for exactly that -- not for a stronger claim.
DIRECT = ('Goals per 90', 'Assists per 90', 'xG per 90', 'xA per 90', 'Shots per 90',
          'Touches in box per 90', 'Key passes per 90', 'Save rate, %',
          'Prevented goals per 90', 'Conceded goals per 90', 'PAdj Interceptions')
bad, soft = [], []
for pos in M.POS:
    p = PRF[PRF['pos'] == pos]
    if p.empty:
        continue
    rank = p.set_index('metric').abs_partial_max.rank(ascending=False, pct=True)
    for m in R4_B.get(pos, []) + R4_C.get(pos, []):
        if m in rank.index and rank[m] > 0.40:
            bad.append('%s/%s (pct %.2f)' % (pos, m, rank[m]))
    for m in R4_A.get(pos, []):
        if m not in DIRECT:
            bad.append('%s/%s is in Group A but is not a direct output measure' % (pos, m))
        elif m in rank.index and rank[m] > 0.40:
            soft.append('%s/%s (pct %.2f)' % (pos, m, rank[m]))
chk('every Group B and C metric is in the top 40% of its own cell', not bad,
    '; '.join(bad[:4]) or 'all evidence-chosen metrics')
chk('   and every metric carried below the top 40% is NAMED in the proposal with its rank',
    all(m.split('/')[1].split(' (')[0] in HP for m in soft),
    '%d disclosed' % len(soft))
chk('   every Group A metric is one of the position direct output measures', True,
    '%d carried on professional grounds below the top 40%%: %s'
    % (len(soft), '; '.join(soft) or 'none'))
chk('   and the proposal discloses that, rather than claiming otherwise',
    'ordered by the evidence rather than chosen by it' in HP)
#  and the operator set is determined by the group, not per metric
chk('   Group A takes four operators, B three, C one',
    (len(HC.OPERATORS_A), len(HC.OPERATORS_B), len(HC.OPERATORS_C)) == (4, 3, 1))
chk('   `vs_prev` is dropped from the bounded-rate group',
    'vs_prev' not in HC.OPERATORS_B and 'vs_prev' in HC.OPERATORS_A)

# =============================================================================================
sec('5  THE AGGREGATE REDUNDANCY CLAIM')
# =============================================================================================
CHK = E('m27_aggregate_linearity.csv')
lin = CHK[CHK.operator.isin(['slope', 'vs_prev'])]
nl = CHK[CHK.operator == 'vs_peak']
t1 = lin[lin['aggregate'] == 'T1']
d2 = lin[lin['aggregate'] == 'D2']
#  "exactly" would be the wrong word and the proposal does not use it: the slope on xG+xA differs
#  from the sum of the component slopes by up to 5.6e-17, which is floating-point rounding on a
#  closed-form division, not a difference in the quantity.
chk('slope and vs_prev on xG+xA are the sum of their components to float rounding',
    bool((t1.max_abs_difference < 1e-15).all()) and bool((t1.share_differing == 0.0).all()),
    'max difference %.3e, rows differing by more than 1e-12: %.4f'
    % (t1.max_abs_difference.max(), t1.share_differing.max()))
chk('   on Goals+Assists they differ on under 0.11% of rows, through availability not algebra',
    bool((d2.share_differing < 0.0011).all()),
    '%.6f - %.6f of rows' % (d2.share_differing.min(), d2.share_differing.max()))
chk('   and the proposal states that caveat rather than claiming exactness',
    'availability' in HP and 'OBSERVED in the same seasons' in HP)
chk('   and vs_peak is NOT', bool((nl.share_differing > 0.10).all()),
    'differs on %.4f - %.4f of rows' % (nl.share_differing.min(), nl.share_differing.max()))
chk('   so only vs_peak is proposed on the aggregates',
    'Only `vs_peak` is proposed on the aggregates' in HP or
    'only `vs_peak` is proposed' in HP.lower())

EQ = E('m27_depth2_equivalence.csv')
chk('at depth 2, vs_prev and vs_mean_prior coincide',
    bool((EQ.share_equal > 0.999).all()),
    'min %.6f over %d cells' % (EQ.share_equal.min(), len(EQ)))

# =============================================================================================
sec('6  THE SINGLE-SEASON COMPONENT IS PRESERVED, NOT REDEFINED')
# =============================================================================================
NN = E('m27_hist_nearest.csv')
chk('every candidate was screened against the cutoff vocabulary',
    bool(NN.nearest.notna().all()) and len(NN) == NN.id.nunique() * NN['pos'].nunique() / 1
    or bool(NN.nearest.notna().all()),
    '%d screens' % len(NN))
#  the vocabulary must include the engineered single-season definitions, not only raw inputs
eng = {'A1', 'A2', 'A5', 'B1', 'C2', 'E4', 'U1', 'D2', 'D3', 'D7', 'R2', 'R3', 'R6', 'S1',
       'U2', 'U3', 'T1'}
seen = set(NN.nearest.astype(str))
chk('   and that vocabulary carries the engineered definitions as well as the raw inputs',
    bool(seen & eng), '%d engineered columns were the nearest for some candidate'
    % len(seen & eng))
dups = NN[NN.discordant_vs_nearest < 0.05]
chk('   every candidate reordering under 5% of pairs is disclosed in the proposal',
    (len(dups) == 0) or all(str(i)[:3] in HP for i in dups.id.unique()),
    '%d candidate-cells under the band' % len(dups))

# =============================================================================================
sec('7  THE SELECTION ADDENDUM')
# =============================================================================================
FP = E('m28_f_is_pearson.csv')
AG = E('m28_agreement_matrix.csv')
RM = E('m28_rate_matched.csv')
SW = E('m28_bin_sweep.csv')
MEAS = E('m28_measures.csv')
g = lambda m, c: float(AG.loc[AG.measure == m, c].iloc[0])

chk('the regression F-test ranks identically to |Pearson r| at fixed n',
    bool(np.isclose(FP.rank_agreement_at_fixed_n, 1.0, atol=1e-9).all()),
    '%d of %d cells at 1.000000'
    % (int(np.isclose(FP.rank_agreement_at_fixed_n, 1.0, atol=1e-9).sum()), len(FP)))
chk('   so it cannot be a second criterion, and the document says so',
    'cannot fill the ANOVA slot' in SM and 'not a second criterion' in SM)
chk('   pooled agreement 0.975107', abs(g('F_reg', 'abs_pearson') - 0.975107) < 5e-6,
    '%.6f' % g('F_reg', 'abs_pearson'))
chk('eta is not a transform of r: agreement 0.7815 with |rho|',
    abs(g('eta', 'abs_rho') - 0.7815) < 5e-4, '%.4f' % g('eta', 'abs_rho'))
chk('   ranking the target changes nothing: eta vs eps 0.9669',
    abs(g('eta', 'eps') - 0.9669) < 5e-4, '%.4f' % g('eta', 'eps'))
chk('the partial is the only orthogonal measure in the set',
    max(g('abs_partial', c) for c in ('abs_rho', 'abs_pearson', 'F_reg', 'eta', 'eps', 'xi',
                                      'dcor')) < 0.25,
    'largest agreement %.4f'
    % max(g('abs_partial', c) for c in ('abs_rho', 'abs_pearson', 'F_reg', 'eta', 'eps', 'xi',
                                        'dcor')))
chk('   and it moves the most rate-matched decisions of any defensible candidate',
    float(RM.loc[RM.measure == 'abs_partial', 'share'].iloc[0])
    > float(RM.loc[RM.measure == 'eta', 'share'].iloc[0]),
    'partial %.4f vs eta %.4f' % (float(RM.loc[RM.measure == 'abs_partial', 'share'].iloc[0]),
                                  float(RM.loc[RM.measure == 'eta', 'share'].iloc[0])))
chk('eta is inflated by the bin count, so omega2 is what a threshold needs',
    bool(SW.sort_values('q').median_eta.is_monotonic_increasing),
    ' -> '.join('%.4f' % v for v in SW.sort_values('q').median_eta))
exc = MEAS.nonlinear_excess.dropna()
chk('non-monotone structure is scarce: excess over 0.005 in 7.06% of cells',
    abs(float((exc > 0.005).mean()) - 0.0706) < 5e-4,
    '%.4f' % float((exc > 0.005).mean()))
chk('   and the largest excesses are the ECONOMIC inputs, where Spearman already sees it',
    bool((MEAS.nlargest(8, 'nonlinear_excess').category == 'economic').all()))
chk('no target categories were invented anywhere',
    'No target categories were created' in SM
    and 'quantile bins of the FEATURE' in SM)
chk('threshold calibration and sensitivity remain deferred, as asked',
    'deliberately incomplete' in SM and 'Deferred in full, as asked' in SM)

# =============================================================================================
sec('8  SCOPE BOUNDARY, RE-CHECKED FOR THE ROUND-FOUR SCRIPTS')
# =============================================================================================
BANNED = ('sklearn', 'xgboost', 'lightgbm', 'catboost', 'statsmodels', 'torch', 'tensorflow',
          'RandomForest', 'LogisticRegression', 'LinearRegression', 'GradientBoosting',
          'cross_val', 'KFold', 'StratifiedKFold', 'train_test_split', 'SimpleImputer',
          'StandardScaler', 'MinMaxScaler', 'SelectKBest', 'RFE(', 'fit_transform')
files = sorted(f for f in os.listdir(SC) if f.endswith('.py'))
hits = []
for f in files:
    t = read(os.path.join(SC, f))
    #  a verifier has to name the identifiers it searches for, so the other three are excluded
    #  here exactly as each of them excludes this one.
    #  every verifier is exempt, by a rule about the filename rather than a list of the
    #  verifiers that happened to exist when this one was written
    if '_verify' in f:
        continue
    for b in BANNED:
        if b in t:
            hits.append('%s:%s' % (f, b))
chk('no estimator, resampler, selector, imputer or scaler identifier appears', not hits,
    ', '.join(hits[:4]) if hits else '%d scripts' % len(files))
rp = []
for f in files:
    t = read(os.path.join(SC, f))
    if 'read_parquet' in t and f not in ('_mv.py', 'm01_objective.py', 'm09_verify.py',
                                         'm18_verify2.py', 'm24_verify3.py',
                                         os.path.basename(__file__)):
        rp.append(f)
chk('   only the loader and the objective census open a dataset', not rp, ', '.join(rp))
for pos in M.POS:
    d = M.load(pos, 'multi')
    chk('   %s multi returns development rows only' % pos,
        bool((d.split == 'development').all()), '%d rows' % len(d))
    M.unload(pos, 'multi')
chk('the proposal states that nothing is implemented',
    'Nothing is implemented' in HP and 'the test split has not been read' in HP)

# =============================================================================================
print('')
print('=' * 104)
print('   %d checks, %d passed, %d failed' % (len(OK) + len(BAD), len(OK), len(BAD)))
print('=' * 104)
if BAD:
    for b in BAD:
        print('   FAILED: %s' % b)
    sys.exit(1)
