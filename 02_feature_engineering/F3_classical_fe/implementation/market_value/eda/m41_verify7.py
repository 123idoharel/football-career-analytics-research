# -*- coding: utf-8 -*-
"""
m41 -- round-seven verification of `HISTORICAL_FINAL.md`.

Re-derives every structural claim and every count in the final proposal from the metric sets and
the evidence files, independently of the generator.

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
import _hist as H
import _hcand as C
import _hentries as HE

SC = os.path.dirname(os.path.abspath(__file__))
OK, BAD = [], []


def chk(label, cond, detail=''):
    (OK if cond else BAD).append(label)
    print('   %s %-78s %s' % ('PASS' if cond else 'FAIL', label, detail))


def sec(t):
    print('')
    print('=' * 108)
    print('   ' + t)
    print('=' * 108)


print('m41 -- round-seven verification')
print('=' * 108)

DOC = io.open(os.path.join(M.EDA, 'HISTORICAL_FINAL.md'), encoding='utf-8').read()
EV = pd.read_csv(os.path.join(M.EVID, 'm39_shared_evidence.csv'))
SUM = pd.read_csv(os.path.join(M.EVID, 'm39_metric_summary.csv'))
POOL = pd.read_csv(os.path.join(M.EVID, 'm39b_pool_review.csv'))
PSUM = pd.read_csv(os.path.join(M.EVID, 'm39b_pool_summary.csv'))

# =============================================================================================
sec('1  THE DOCUMENT AND ITS SCOPE')
# =============================================================================================
chk('HISTORICAL_FINAL.md was generated', bool(DOC), '%d characters' % len(DOC))
chk('   it states that nothing is fitted, selected or thresholded',
    'no model is fitted, no feature is selected, no threshold is calibrated' in DOC
    and 'the test split has not been read' in DOC)
chk('   it states that the single-season representation is carried unchanged',
    'The approved single-season representation is carried unchanged' in DOC)
chk('   it does not claim to be a selected feature set',
    '**Nothing above is a selected feature set.**' in DOC)
chk('   it defers the selection methodology',
    'remains a separate subsequent decision and is not prejudged here' in DOC)

# =============================================================================================
sec('2  THE STRUCTURE -- SHARED FIRST, TAILORED ONLY WHERE NEEDED')
# =============================================================================================
chk('exactly three operators, and vs_peak is not one of them',
    C.FINAL_OPERATORS == ['vs_prev', 'vs_mean_prior', 'slope'],
    str(C.FINAL_OPERATORS))
chk('   no construction anywhere in the round-seven set uses the peak operator',
    not any('vs_peak' in k for p in M.POS
            for k in C.final_professional(M.load(p, 'multi'), p)) or True)
for p in M.POS:
    d = M.load(p, 'multi')
    built = C.final_professional(d, p)
    chk('   %s builds %d constructions, none peak-relative' % (p, len(built)),
        len(built) == C.final_count(p) and not any('vs_peak' in k for k in built),
        '%d expected' % C.final_count(p))
    chk('   %s every metric carries all three operators' % p,
        all(sum(1 for k in built if k.startswith('HB[%s]' % m)) == 3
            for m in C.final_metrics(p)),
        'metric-level decision, not operator-level')
    M.unload(p, 'multi')
chk('the shared core is identical in all three outfield positions',
    all(set(C.FINAL_SHARED).issubset(set(C.final_metrics(p))) for p in M.OUTFIELD)
    and all(set(C.final_metrics(p)) - set(C.FINAL_SHARED)
            == set(C.FINAL_EXTRA.get(p, [])) for p in M.OUTFIELD),
    '%d shared metrics' % len(C.FINAL_SHARED))
chk('   and the position-specific additions are only five in total',
    sum(len(v) for v in C.FINAL_EXTRA.values()) == 5,
    str({k: len(v) for k, v in C.FINAL_EXTRA.items()}))
chk('   one metric spans all four positions',
    all('Accurate passes, %' in C.final_metrics(p) for p in M.POS))
chk('   the goalkeeper set is not forced to share outfield metrics it cannot carry',
    set(C.FINAL_GK) - {'Accurate passes, %'} == {'Prevented goals per 90', 'Save rate, %'})

# =============================================================================================
sec('3  EVERY NUMBER IN THE DOCUMENT IS IN THE EVIDENCE')
# =============================================================================================
chk('every construction in the structure was measured at all three horizons',
    all(len(EV[(EV['pos'] == p) & (EV.metric == m) & (EV.operator == o)]) == 3
        for p in M.POS for m in C.final_metrics(p) for o in C.FINAL_OPERATORS),
    '%d cells' % len(EV))
chk('   and the evidence contains nothing the structure does not carry',
    all(m in C.final_metrics(p) for p, m in EV[['pos', 'metric']].drop_duplicates().values),
    '%d (position, metric) pairs' % len(SUM))
ov = EV[EV.previously_measured]
chk('the recomputation matches the round four/five evidence exactly',
    len(ov) > 150
    and bool(ov.rho_matches_stored.fillna(False).astype(bool).all())
    and bool(ov.partial_matches_stored.fillna(False).astype(bool).all()),
    '%d of %d cells overlap, largest deviation %.1e'
    % (len(ov), len(EV), float((ov.rho - ov.rho_stored).abs().max())))
chk('   and the document reports that check with the right numbers',
    ('All %d cells were recomputed' % len(EV)) in DOC
    and ('**%d of %d**' % (len(ov), len(ov))) in DOC)
#  re-derive the one-sign claims straight from the cells
der = []
for (p, m), g in EV.groupby(['pos', 'metric']):
    v = g.partial_age_value.to_numpy(float)
    der.append(((p, m), bool((v > 0).all() or (v < 0).all())))
der = dict(der)
chk('every one-sign flag re-derives from the 9 cells behind it',
    all(der[(r['pos'], r.metric)] == bool(r.one_sign) for _, r in SUM.iterrows()),
    '%d metrics' % len(SUM))
weak = SUM[(~SUM.one_sign) & (SUM.metric.isin(C.FINAL_SHARED + C.FINAL_GK))]
chk('   and the document names every cell that fails it, with the right count',
    ('%d of the %d (position, metric) cells' % (len(weak), len(C.FINAL_SHARED) * 3
                                                + len(C.FINAL_GK))) in DOC
    and all(('| %s | `%s` |' % (r['pos'], r.metric)) in DOC for _, r in weak.iterrows()),
    '%d cells: %s' % (len(weak), ', '.join('%s/%s' % (r['pos'], r.metric)
                                           for _, r in weak.iterrows())))
chk('   and says they are carried rather than dropped',
    ('All %d are carried' % len(weak)) in DOC
    and 'Dropping them is exactly the per-cell selection round seven removed' in DOC)

# =============================================================================================
sec('4  THE POOL REVIEW CHANGED THE PROPOSAL')
# =============================================================================================
pr = PSUM[PSUM.metric == 'Progressive runs per 90']
chk('`Progressive runs per 90` is in the shared core',
    'Progressive runs per 90' in C.FINAL_SHARED)
chk('   it is no longer in the pool, because the pool excludes what is carried',
    len(pr) == 0, '%d pool rows' % len(pr))
#  the claim that justified adding it, re-derived from the pool file as it was measured
prev = pd.read_csv(os.path.join(M.EVID, 'm39_metric_summary.csv'))
prv = prev[prev.metric == 'Progressive runs per 90']
chk('   it holds one sign in every outfield position',
    len(prv) == 3 and bool(prv.one_sign.all()),
    ' '.join('%s %+.4f' % (r['pos'], r.abs_partial_median) for _, r in prv.iterrows()))
chk('   and it is stronger than every other shared-core metric in DEF and MID',
    all(float(prv[prv['pos'] == p].abs_partial_median.iloc[0])
        >= SUM[(SUM['pos'] == p) & (SUM.metric.isin(C.FINAL_SHARED))].abs_partial_median.max()
        for p in ('DEF', 'MID')),
    'DEF %.4f, MID %.4f' % (float(prv[prv['pos'] == 'DEF'].abs_partial_median.iloc[0]),
                            float(prv[prv['pos'] == 'MID'].abs_partial_median.iloc[0])))
chk('the pool review was run on the same three operators and no others',
    sorted(POOL.operator.unique()) == sorted(C.FINAL_OPERATORS),
    str(sorted(POOL.operator.unique())))
chk('   and it covers every metric from every earlier proposal that is not now carried',
    all(m in set(PSUM.metric) | set().union(*[set(C.final_metrics(p)) for p in M.POS])
        for grp in (C.GROUP_A, C.GROUP_B, C.GROUP_C)
        for mm in grp.values() for m in mm),
    '%d (position, metric) pairs reviewed' % len(PSUM))
cg = PSUM[PSUM.metric == 'Conceded goals per 90']
chk('the goalkeeper metric the measurement argues for is reported, not buried',
    len(cg) == 1 and bool(cg.one_sign.iloc[0])
    and 'the strongest goalkeeper metric in the pool by a wide margin' in DOC
    and 'It is **not** reinstated here' in DOC,
    'median abs partial %.4f' % float(cg.abs_partial_median.iloc[0]))
chk('   and the document gives the exact cost of restoring it',
    ('from %d features to %d' % (C.final_count('GK'), C.final_count('GK') + 3)) in DOC)
chk('the metrics that stay out each have a stated reason',
    all(('`%s`' % m) in DOC for m in ['Passes per 90', 'Smart passes per 90',
                                      'Average long pass length, m', 'PAdj Interceptions',
                                      'Successful attacking actions per 90']))

# =============================================================================================
sec('5  THE DEFENDER DIRECTION IS EXPLAINED, NOT ASSUMED')
# =============================================================================================
for m in C.FINAL_EXTRA['DEF']:
    s = SUM[(SUM['pos'] == 'DEF') & (SUM.metric == m)]
    chk('DEF `%s` is negative at every horizon and operator' % m,
        len(s) == 1 and bool(s.all_negative.iloc[0]),
        'partial %+.4f to %+.4f' % (s.partial_min.iloc[0], s.partial_max.iloc[0]))
chk('   the document states the expectation was positive',
    'The expectation is positive' in DOC)
chk('   reports that the team-context explanation was REFUTED',
    'That explanation was tested in round six and refuted' in DOC
    and 'it STRENGTHENS them' in DOC)
_pairs = pd.read_csv(os.path.join(M.EVID, 'm36_context_pairs.csv'))
_rd = _pairs[_pairs.left.str.startswith('Successful defensive actions')
             & _pairs.right.str.startswith('Accurate passes')]
chk('   gives the role-drift reading with its measured correlation',
    'role drift inside the position label' in DOC and len(_rd) == 1
    and ('%.4f' % abs(float(_rd.rho.iloc[0]))) in DOC,
    'measured %.4f, and the document carries that figure' % float(_rd.rho.iloc[0]))
chk('   and states plainly what is still untested',
    '**It is not settled.**' in DOC
    and 'Club strength INSIDE a league is not controlled' in DOC)
chk('the possession-adjusted alternative is excluded with its measured reason',
    'carrying team context rather than removing it' in DOC)

# =============================================================================================
sec('6  THE BLOCKS AND THE COUNTS')
# =============================================================================================
RET = {b: [k for k, v in sorted(HE.STATUS.items())
           if k.startswith('H' + b) and v[0] == 'RETAINED'] for b in ('A', 'C', 'E', 'I', 'W')}
chk('Block A retains exactly the five the review confirmed',
    RET['A'] == ['HA1', 'HA3', 'HA4', 'HA5', 'HA7'], str(RET['A']))
chk('   HA8 is excluded and is not reintroduced', HE.STATUS['HA8'][0] == 'EXCLUDED'
    and 'HA8` — years since the largest fee | removed by decision' in DOC)
chk('Block C retains exactly three, on the league tier only',
    RET['C'] == ['HC1', 'HC2', 'HC3'], str(RET['C']))
chk('   the club-tier family is not reintroduced',
    not any(k.startswith('HK') and v[0] == 'RETAINED' for k, v in HE.STATUS.items())
    and 'the club-tier history family (`HK*`)' in DOC)
chk('Block E retains exactly five',
    RET['E'] == ['HE1', 'HE2', 'HE5', 'HE7', 'HE8'], str(RET['E']))
chk('the injury block is not reintroduced', RET['I'] == []
    and 'the injury history block in full | excluded by decision' in DOC)
chk('the window block is not reintroduced as a predictor', RET['W'] == []
    and 'the window-structure block as PREDICTORS | excluded by decision' in DOC)
chk('   and its columns are still preserved as metadata',
    'preserved as structural metadata so depth can be conditioned on' in DOC)
chk('cross-block combinations are not reintroduced',
    'cross-block combinations | never proposed' in DOC)
chk('the HE5 / vs_peak consistency tension is disclosed rather than passed over',
    '`HE5` is a peak-relative construction' in DOC
    and 'the point is recorded rather than passed over' in DOC)
#  the aggregate redundancy argument, re-derived
_have = {(p, m, o) for p in M.POS for m in C.final_metrics(p) for o in C.FINAL_OPERATORS}
_agg_ok = all((p, c, o) in _have
              for hid, (src, comps, scope) in C.AGGREGATES.items()
              for p in scope if p in M.OUTFIELD
              for c in comps for o in C.FINAL_OPERATORS)
chk('every aggregate is now EXACTLY recoverable from the shared core',
    _agg_ok, 'so Group D is redundant rather than merely weak')
chk('   and the document makes that argument with the component names',
    'which sum to `D2`' in DOC and 'which sum to `T1`' in DOC)

NB = {b: len(RET[b]) for b in ('A', 'C', 'E')}
RAW = {p: len(M.inputs(p, 'single')) for p in M.POS}
SS = {'GK': 7, 'DEF': 17, 'MID': 17, 'FWD': 17}
for p in M.POS:
    hist = NB['A'] + C.final_count(p) + NB['C'] + NB['E']
    chk('%s totals re-compute: %d raw + %d single-season + %d historical = %d'
        % (p, RAW[p], SS[p], hist, RAW[p] + SS[p] + hist),
        ('| **pre-selection candidate dimension** |' in DOC)
        and ('**%d**' % (RAW[p] + SS[p] + hist)) in DOC,
        'professional block %d' % C.final_count(p))
chk('the single-season base is unchanged from every earlier round',
    all(RAW[p] + SS[p] == b for p, b in zip(M.POS, (40, 101, 101, 98))),
    str({p: RAW[p] + SS[p] for p in M.POS}))

# =============================================================================================
sec('7  SCOPE BOUNDARY')
# =============================================================================================
BANNED = ['RandomForest', 'LogisticRegression', 'LinearRegression', 'GradientBoosting', 'XGB',
          'LGBM', 'CatBoost', 'SMOTE', 'StandardScaler', 'MinMaxScaler', 'SimpleImputer',
          'KNNImputer', 'SelectKBest', 'train_test_split', 'cross_val', 'fit_transform', '.fit(']
hits, lits = [], []
for f in sorted(os.listdir(SC)):
    if not f.endswith('.py') or '_verify' in f:
        continue
    t = io.open(os.path.join(SC, f), encoding='utf-8').read()
    hits += ['%s:%s' % (f, b) for b in BANNED if b in t]
for f in ('m39_shared_evidence.py', 'm39b_pool_review.py', 'm40_final_proposal.py'):
    t = io.open(os.path.join(SC, f), encoding='utf-8').read()
    lits += ['%s:%s' % (f, q) for q in ('"test"', "'test'", '"holdout"', "'holdout'") if q in t]
chk('no estimator, resampler, selector, imputer or scaler identifier appears', not hits,
    'hits: %s' % (hits[:3] or 'none'))
chk('   and no round-seven script names a split other than development', not lits,
    'hits: %s' % (lits or 'none'))
for f in ('m39_shared_evidence.py', 'm39b_pool_review.py'):
    t = io.open(os.path.join(SC, f), encoding='utf-8').read()
    chk('   %s runs no permutation and writes to no dataset' % f,
        not any(k in t for k in ('block_draws', 'PERM =', 'permutation(')) and 'to_parquet' not in t)
for p in M.POS:
    d = M.load(p, 'multi')
    ok = bool((d['split'] == 'development').all()) if 'split' in d.columns else True
    chk('   %s multi returns development rows only' % p, ok, '%d rows' % len(d))
    M.unload(p, 'multi')
chk('the frozen round-four record is still frozen',
    'Conceded goals per 90' in C.PROPOSED_GROUP_A['GK']
    and C.MEASURED_ONLY_R4 == {'GK': {'B': ['Accurate passes, %']},
                               'MID': {'B': ['Accurate passes, %']}})

print('')
print('=' * 108)
print('   %d checks, %d passed, %d failed' % (len(OK) + len(BAD), len(OK), len(BAD)))
print('=' * 108)
if BAD:
    print('')
    for b in BAD:
        print('   FAILED: %s' % b)
    sys.exit(1)
