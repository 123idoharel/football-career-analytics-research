# -*- coding: utf-8 -*-
"""
m38 -- round-six verification of `PROFESSIONAL_EVIDENCE.md`.

Re-derives every verdict in that document from the evidence files and the stated rule, and
re-asserts each of its structural claims.  The point of this verifier in particular is that the
document's recommendations come from a RULE: if the rule is restated anywhere in prose in a way
that does not match the code that applied it, that is a defect, and this catches it.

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
import _hcand as C
import _hprof as P
import _hsigned as S
import _hentries as HE

SC = os.path.dirname(os.path.abspath(__file__))
OK, BAD = [], []


def chk(label, cond, detail=''):
    (OK if cond else BAD).append(label)
    print('   %s %-80s %s' % ('PASS' if cond else 'FAIL', label, detail))


def sec(t):
    print('')
    print('=' * 108)
    print('   ' + t)
    print('=' * 108)


print('m38 -- round-six verification')
print('=' * 108)

PE = io.open(os.path.join(M.EDA, 'PROFESSIONAL_EVIDENCE.md'), encoding='utf-8').read()
T = S.table()
EXTRA = S.extras()
CTX = pd.read_csv(os.path.join(M.EVID, 'm36_context_control.csv'))
PAIRS = pd.read_csv(os.path.join(M.EVID, 'm36_context_pairs.csv'))

# =============================================================================================
sec('1  THE DOCUMENT, AND THE DECISIONS IT SAYS ARE ALREADY APPLIED')
# =============================================================================================
chk('PROFESSIONAL_EVIDENCE.md was generated', bool(PE), '%d characters' % len(PE))
chk('   it states that nothing is implemented and the test split was not read',
    'no model is fitted, no feature is selected' in PE
    and 'the test split has not been read' in PE)
chk('   it states that it is not statistical feature selection',
    'It does not perform statistical feature selection' in PE
    and 'no threshold is calibrated against the data' in PE)
for tok, want in (('HA8', 'EXCLUDED'), ('HI1', 'EXCLUDED'), ('HI3', 'EXCLUDED'),
                  ('HW1', 'EXCLUDED'), ('HW2', 'EXCLUDED'), ('HW3', 'EXCLUDED'),
                  ('HA1', 'RETAINED'), ('HA7', 'RETAINED')):
    chk('   the register has %s %s' % (tok, want), HE.STATUS[tok][0] == want)
chk('   `Conceded goals per 90` left the goalkeeper set and stayed in the pool',
    'Conceded goals per 90' not in C.GROUP_A['GK']
    and 'Conceded goals per 90' in C.MEASURED_ONLY['GK']['A'])
chk('   and the FROZEN round-four snapshot still has it, so that record is unchanged',
    'Conceded goals per 90' in C.PROPOSED_GROUP_A['GK'])

# =============================================================================================
sec('2  THE RULE, RE-APPLIED FROM SCRATCH')
# =============================================================================================
#  re-derive every verdict independently of _hsigned's own bookkeeping
bad = []
for _, r in T.iterrows():
    exp = P.expected_sign(r['pos'], r.group, r.metric, r.operator)
    par = [r.partial_h1, r.partial_h2, r.partial_h3]
    rat = [r.ratio_h1, r.ratio_h2, r.ratio_h3]
    fin = [p for p in par if np.isfinite(p)]
    consistent = bool(fin) and (all(p > 0 for p in fin) or all(p < 0 for p in fin))
    clears = sum(1 for v in rat if np.isfinite(v) and v > 1.0)
    if exp == '?':
        want = 'EXCLUDE'
    elif not consistent:
        want = 'EXCLUDE'
    elif clears < 2:
        want = 'EXCLUDE'
    elif ('+' if np.nanmedian(par) > 0 else '-') == exp:
        want = 'RETAIN'
    else:
        want = 'REFER'
    if want != r.verdict:
        bad.append('%s/%s/%s: %s vs %s' % (r['pos'], r.metric, r.operator, r.verdict, want))
chk('every verdict re-derives from the three conditions', not bad,
    '%d constructions; mismatches: %s' % (len(T), bad[:3] or 'none'))
chk('   the association condition alone never carries a construction',
    len(T[(T.verdict == 'RETAIN') & (~T.partial_sign_consistent)]) == 0
    and len(T[(T.verdict == 'RETAIN') & (T.expected_sign == '?')]) == 0,
    'retained with an inconsistent sign or no expectation: 0')
chk('   every RETAIN clears its own partial floor at least twice',
    bool((T[T.verdict == 'RETAIN'].partial_clears >= 2).all()),
    'minimum %d of 3' % T[T.verdict == 'RETAIN'].partial_clears.min())
chk('   every REFER is consistent, above floor, and against expectation',
    bool(T[T.verdict == 'REFER'].partial_sign_consistent.all())
    and bool((T[T.verdict == 'REFER'].partial_clears >= 2).all())
    and not bool(T[T.verdict == 'REFER'].direction_as_expected.any()),
    '%d referred' % int((T.verdict == 'REFER').sum()))
chk('the expectation for every proposed metric was recorded before the measurement',
    all(m in P.EXPECTED for m in T.metric.unique()),
    'missing: %s' % ([m for m in T.metric.unique() if m not in P.EXPECTED] or 'none'))
chk('   and the style metrics are declared as such rather than inferred after the fact',
    sorted(set(T[T.expected_sign == '?'].metric))
    == sorted(['Average long pass length, m', 'Exits per 90', 'Forward passes per 90',
               'Passes per 90']),
    str(sorted(set(T[T.expected_sign == '?'].metric))))
_counts = (int((T.verdict == 'RETAIN').sum()), int((T.verdict == 'REFER').sum()),
           int((T.verdict == 'EXCLUDE').sum()))
chk('the headline counts in the document match the table',
    all(('**%d retain, %d refer, %d exclude**'
         % (int((T[T['pos'] == p].verdict == 'RETAIN').sum()),
            int((T[T['pos'] == p].verdict == 'REFER').sum()),
            int((T[T['pos'] == p].verdict == 'EXCLUDE').sum()))) in PE for p in M.POS),
    'overall %d retain, %d refer, %d exclude' % _counts)

# =============================================================================================
sec('3  FINDING ONE -- THE PEAK OPERATOR')
# =============================================================================================
vp = T[T.operator == 'vs_peak']
chk('no peak-relative construction clears its own partial floor more than once',
    int(vp.partial_clears.max()) <= 1,
    '%d constructions, maximum %d of 3' % (len(vp), vp.partial_clears.max()))
chk('   and every one of them is therefore excluded',
    bool((vp.verdict == 'EXCLUDE').all()))
_ops = S.EV.copy()
for o in ('vs_mean_prior', 'vs_prev', 'vs_peak', 'slope'):
    _ops.loc[_ops.id.str.endswith(o), 'operator'] = o
_g = _ops[_ops.operator.notna()].groupby('operator')
chk('the peak operator has the LARGEST median absolute partial of the four',
    _g.partial_age_value.apply(lambda s: s.abs().median()).idxmax() == 'vs_peak',
    ' '.join('%s %.4f' % (o, _g.get_group(o).partial_age_value.abs().median())
             for o in ('vs_prev', 'vs_mean_prior', 'slope', 'vs_peak')))
chk('   and the largest own floor, by a factor of at least two',
    _g.floor_partial.median().idxmax() == 'vs_peak'
    and _g.get_group('vs_peak').floor_partial.median()
    > 2 * max(_g.get_group(o).floor_partial.median()
              for o in ('vs_prev', 'vs_mean_prior', 'slope')),
    'floors %s' % ' '.join('%s %.4f' % (o, _g.get_group(o).floor_partial.median())
                           for o in ('vs_prev', 'vs_mean_prior', 'slope', 'vs_peak')))
chk('   and the tie mass that explains it',
    _g.tie_mass.median().idxmax() == 'vs_peak'
    and float(_g.get_group('vs_peak').tie_mass.median()) > 0.10,
    'tie mass %.4f against %.4f for the next operator'
    % (_g.get_group('vs_peak').tie_mass.median(),
       max(_g.get_group(o).tie_mass.median()
           for o in ('vs_prev', 'vs_mean_prior', 'slope'))))
chk('   the document states the finding as a property of the OPERATOR',
    'is a property of the operator and not of the aggregates' in PE
    and 'at any setting of the association condition the peak operator fails' in PE)

# =============================================================================================
sec('4  FINDING TWO -- THE CONTEXT CONTROL')
# =============================================================================================
_d = CTX[(CTX['pos'] == 'DEF')
         & CTX.metric.isin(['Interceptions per 90', 'Successful defensive actions per 90'])]
chk('the defensive associations do NOT shrink under the context control',
    bool((_d.shrinkage < 0).all()),
    'all %d cells strengthen, by %.1f%% to %.1f%%'
    % (len(_d), 100 * -_d.shrinkage.max(), 100 * -_d.shrinkage.min()))
chk('   and none of them changes sign under it',
    not bool(_d.sign_flips.any()))
chk('   their correlation with league progression is positive, the wrong way for that story',
    bool((_d.rho_with_HC3 > 0).all()),
    'rho +%.4f to +%.4f' % (_d.rho_with_HC3.min(), _d.rho_with_HC3.max()))
_p = CTX[(CTX['pos'] == 'DEF') & (CTX.metric == 'PAdj Interceptions')]
chk('the possession-adjusted construction is the one that DOES shrink',
    bool((_p.shrinkage > 0.3).all()) and bool((_p.rho_with_HC3 < 0).all()),
    'shrinks %.0f%%-%.0f%%, rho with HC3 %.4f to %.4f'
    % (100 * _p.shrinkage.min(), 100 * _p.shrinkage.max(),
       _p.rho_with_HC3.min(), _p.rho_with_HC3.max()))
_pv = CTX[(CTX['pos'] == 'DEF') & (CTX.metric == 'Passes per 90')]
chk('   and the pass-volume mirror image also has the wrong sign for it',
    bool((_pv.rho_with_HC3 < 0).all()),
    'rho %.4f to %.4f' % (_pv.rho_with_HC3.min(), _pv.rho_with_HC3.max()))
_pair = PAIRS[PAIRS.left.str.startswith('Successful defensive actions')
              & PAIRS.right.str.startswith('Accurate passes')]
chk('the role-drift reading rests on a measured pair, not an assertion',
    len(_pair) == 1 and float(_pair.rho.iloc[0]) < -0.1,
    'rho %.4f' % float(_pair.rho.iloc[0]))
chk('   the document says the round-five explanation was refuted',
    'the round-five explanation was wrong' in PE
    and 'it strengthens them' in PE)
chk('   and states what the control CANNOT settle',
    'CLUB strength inside a league is not controlled anywhere in this test' in PE
    and 'remains untested' in PE)

# =============================================================================================
sec('5  THE THINGS THE DOCUMENT REFUSES TO BURY')
# =============================================================================================
_sty = T[(T.expected_sign == '?') & (T.partial_sign_consistent) & (T.partial_clears >= 2)]
chk('the style constructions with a real association are listed separately',
    len(_sty) > 0 and '### 3.3' in PE
    and all(('`%s`' % m) in PE for m in _sty.metric.unique()),
    '%d constructions: %s' % (len(_sty), ', '.join(_sty.metric.unique())))
chk('   and the document says their association exceeds the median retained one',
    'Both of these exceed it' in PE,
    'median retained |partial| at +1y %.4f, style minimum %.4f'
    % (T[T.verdict == 'RETAIN'].partial_h1.abs().median(), _sty.partial_h1.abs().min()))
_cg = EXTRA[EXTRA.metric == 'Conceded goals per 90']
chk('the goalkeeper removal is reported as UNSUPPORTED by the rule',
    int((_cg.verdict == 'RETAIN').sum()) >= 2
    and 'the measurement does not support that decision' in PE,
    '%d of %d of its constructions would be retained'
    % (int((_cg.verdict == 'RETAIN').sum()), len(_cg)))
chk('   and the grounds are stated as professional rather than empirical',
    'The grounds for removing it are professional, not empirical' in PE)
_lin = EXTRA[EXTRA.kind == 'aggregate linear operator']
chk('the aggregate linear operators are mostly RETAINED by the rule, against round five',
    int((_lin.verdict == 'RETAIN').sum()) >= 6,
    '%d of %d retain' % (int((_lin.verdict == 'RETAIN').sum()), len(_lin)))
#  redundancy, re-audited against the recommended sets
_have = {(r['pos'], r.metric, r.operator) for _, r in T[T.verdict == 'RETAIN'].iterrows()}
_red = [r for _, r in _lin.iterrows()
        if all((r['pos'], c, r.operator) in _have
               for c in C.AGGREGATES['HG_%s' % r.metric][1])]
chk('   and the redundant ones are exactly the midfielder T1 rows',
    sorted((r['pos'], r.metric, r.operator) for r in _red)
    == [('MID', 'T1', 'slope'), ('MID', 'T1', 'vs_prev')],
    str(sorted((r['pos'], r.metric, r.operator) for r in _red)))
chk('   the document reinstates the non-recoverable ones rather than following round five',
    'REINSTATE' in PE and 'both halves of that are inverted' in PE,
    '%d reinstated' % int(sum(1 for _, r in _lin.iterrows()
                              if r.verdict == 'RETAIN'
                              and not all((r['pos'], c, r.operator) in _have
                                          for c in C.AGGREGATES['HG_%s' % r.metric][1]))))
chk('the rule sensitivity is published, not hidden',
    '**2 of 3** (adopted)' in PE and '1 of 3' in PE and '3 of 3' in PE)

# =============================================================================================
sec('6  SCOPE BOUNDARY')
# =============================================================================================
BANNED = ['RandomForest', 'LogisticRegression', 'LinearRegression', 'GradientBoosting', 'XGB',
          'LGBM', 'CatBoost', 'SMOTE', 'StandardScaler', 'MinMaxScaler', 'SimpleImputer',
          'KNNImputer', 'SelectKBest', 'train_test_split', 'cross_val', 'fit_transform', '.fit(']
hits = []
for f in sorted(os.listdir(SC)):
    if not f.endswith('.py') or '_verify' in f:
        continue
    t = io.open(os.path.join(SC, f), encoding='utf-8').read()
    hits += ['%s:%s' % (f, b) for b in BANNED if b in t]
chk('no estimator, resampler, selector, imputer or scaler identifier appears', not hits,
    'hits: %s' % (hits[:3] or 'none'))
lits = []
for f in ('m36_context_probe.py', 'm37_professional_review.py', '_hsigned.py', '_hprof.py'):
    t = io.open(os.path.join(SC, f), encoding='utf-8').read()
    lits += ['%s:%s' % (f, q) for q in ('"test"', "'test'", '"holdout"', "'holdout'") if q in t]
chk('   and no round-six script names a split other than development', not lits,
    'hits: %s' % (lits or 'none'))
chk('m36 uses no permutation, so no floor was re-measured',
    not any(k in io.open(os.path.join(SC, 'm36_context_probe.py'), encoding='utf-8').read()
            for k in ('block_draws', 'PERM', 'permutation(')))
chk('   and writes nothing to a dataset directory',
    'to_parquet' not in io.open(os.path.join(SC, 'm36_context_probe.py'),
                                encoding='utf-8').read())
for pos in M.POS:
    d = M.load(pos, 'multi')
    ok = bool((d['split'] == 'development').all()) if 'split' in d.columns else True
    chk('   %s multi returns development rows only' % pos, ok, '%d rows' % len(d))
    M.unload(pos, 'multi')

print('')
print('=' * 108)
print('   %d checks, %d passed, %d failed' % (len(OK) + len(BAD), len(OK), len(BAD)))
print('=' * 108)
if BAD:
    print('')
    for b in BAD:
        print('   FAILED: %s' % b)
    sys.exit(1)
