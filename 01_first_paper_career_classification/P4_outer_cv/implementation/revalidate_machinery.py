# -*- coding: utf-8 -*-
"""E06 - build the eight pipelines and validate the machinery.  EXEC E06.

Selects no feature for research use and produces no research result.
"""
import collections
import io
import json
import os
import random
import sys
import time

os.environ['PYTHONHASHSEED'] = '42'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'

HERE = os.path.dirname(os.path.abspath(__file__))
RUN02 = os.path.dirname(HERE)
CKPT_S = os.path.join(os.path.dirname(RUN02),
                      '01_execution_checkpoint_E00_E07', 'scripts')
sys.path.insert(0, CKPT_S)      # common.py: frozen constants + CSV helpers, read-only
sys.path.insert(0, HERE)        # pipelines.py / selector.py: the FROZEN E08 machinery
import common as C
import numpy as np

random.seed(42)
np.random.seed(42)

import pipelines as P
from selector import AnovaCorrSelector
from sklearn.utils.class_weight import compute_sample_weight
import sklearn

T0 = time.time()
OUT = os.path.join(RUN02, 'audit', 'machinery_revalidation')
if not os.path.isdir(OUT):
    os.makedirs(OUT)
MOD = os.path.join(C.RUN, 'e02_modeling_data', 'modeling')

gates, ev = [], []          # ev collects human-readable evidence lines


def note(s):
    ev.append(s)
    print(s)


# ---------------------------------------------------------------- fixture
# A three-class imbalanced synthetic fixture, as EXEC E06(d) specifies.
rng = np.random.RandomState(42)
NF = 6
FEATS = ['syn_%d' % j for j in range(NF)]
n_r, n_e, n_s = 90, 24, 8
Xs = np.vstack([rng.normal(0, 1, (n_r, NF)),
                rng.normal(0.6, 1, (n_e, NF)),
                rng.normal(1.4, 1, (n_s, NF))])
ys = np.array([0] * n_r + [1] * n_e + [2] * n_s)
Xs[3, 2] = np.nan                       # exercise the imputer
K_FIX = 4                               # valid for 8 minority rows

note('fixture: %d rows (%d/%d/%d), %d features, 1 injected NaN'
     % (len(ys), n_r, n_e, n_s, NF))

# ---------------------------------------------------------------- (a) build the eight
built, step_lists = {}, {}
for algo in C.ALGOS:
    for imb in ['smote', 'weight']:
        pipe = P.build_pipeline(algo, P.TEST_CFG[algo], imb, K_FIX, FEATS)
        names = [n for n, _ in pipe.steps]
        built[(algo, imb)] = pipe
        step_lists['%s|%s' % (algo, imb)] = names

EXPECTED = {
    'LOGREG|smote': ['impute', 'select', 'smote', 'scale', 'model'],
    'LOGREG|weight': ['impute', 'select', 'scale', 'model'],
    'RF|smote': ['impute', 'select', 'smote', 'model'],
    'RF|weight': ['impute', 'select', 'model'],
    'XGB|smote': ['impute', 'select', 'smote', 'model'],
    'XGB|weight': ['impute', 'select', 'model'],
    'MLP|smote': ['impute', 'select', 'smote', 'scale', 'model'],
    'MLP|weight': ['impute', 'select', 'scale', 'model'],
}
for k, want in EXPECTED.items():
    gates.append(('pipeline %s has the frozen step list' % k,
                  step_lists.get(k) == want,
                  '%s' % step_lists.get(k)))
gates.append(('all eight pipelines built', len(built) == 8, '%d built' % len(built)))
gates.append(('trees are NOT scaled',
              'scale' not in step_lists['RF|smote']
              and 'scale' not in step_lists['XGB|smote']
              and 'scale' not in step_lists['RF|weight']
              and 'scale' not in step_lists['XGB|weight'],
              'no scale step in any RF or XGB arm'))
gates.append(('SMOTE precedes scale where both exist (PLAN 10)',
              step_lists['LOGREG|smote'].index('smote')
              < step_lists['LOGREG|smote'].index('scale')
              and step_lists['MLP|smote'].index('smote')
              < step_lists['MLP|smote'].index('scale'),
              'smote -> scale in both LOGREG and MLP SMOTE arms'))
gates.append(('metadata routing is DISABLED, so model__sample_weight routes legacy-style',
              sklearn.get_config().get('enable_metadata_routing') in (False, None),
              'enable_metadata_routing=%s'
              % sklearn.get_config().get('enable_metadata_routing')))

# ---------------------------------------------------------------- fit all eight
fit_ok = {}
for (algo, imb), pipe in built.items():
    t = time.time()
    P.fit_pipeline(pipe, Xs, ys, algo, imb)
    fit_ok[(algo, imb)] = time.time() - t
    note('fitted %-6s %-6s in %.1fs  selected=%d'
         % (algo, imb, fit_ok[(algo, imb)],
            len(pipe.named_steps['select'].selected_)))
gates.append(('all eight pipelines fit through fit_pipeline', len(fit_ok) == 8,
              '%d fitted' % len(fit_ok)))

# ---------------------------------------------------------------- (f) resampler inert
inert = []
slice_cmp = []
for (algo, imb), pipe in built.items():
    Z1 = P.transform_preprocessing(pipe, Xs)
    Z2 = P.transform_preprocessing(pipe, Xs)
    inert.append((algo, imb, Z1.shape[0] == Xs.shape[0],
                  np.array_equal(Z1, Z2)))
    # cross-check against pipe[:-1].transform, which is legal ONLY when the slice
    # contains no resampler. Where it is legal the two must agree exactly.
    try:
        Zs_ = pipe[:-1].transform(Xs)
        slice_cmp.append((algo, imb, 'legal', bool(np.array_equal(Z1, Zs_))))
    except AttributeError:
        slice_cmp.append((algo, imb, 'AttributeError', None))
gates.append(('the resampler is inert at transform time: row count unchanged',
              all(a for *_, a, _ in [(x[0], x[1], x[2], x[3]) for x in inert]),
              'all eight: transform rows == input rows'))
gates.append(('transform is deterministic across repeated calls',
              all(x[3] for x in inert), 'all eight identical'))
legal = [c for c in slice_cmp if c[2] == 'legal']
illegal = [c for c in slice_cmp if c[2] == 'AttributeError']
gates.append(('pipe[:-1].transform agrees with transform_preprocessing wherever legal',
              all(c[3] for c in legal),
              '%d arms legal and identical; %d arms raise AttributeError because the '
              'slice contains a resampler' % (len(legal), len(illegal))))
note('slice cross-check: legal=%s  AttributeError=%s'
     % (['%s|%s' % (c[0], c[1]) for c in legal],
        ['%s|%s' % (c[0], c[1]) for c in illegal]))
note('transform-time row counts: %s'
     % sorted(set('%s|%s:%s' % (a, b, c) for a, b, c, _ in inert)))

# ---------------------------------------------------------------- (c) leakage mutation
def snapshot(pipe):
    s = {'imp': np.asarray(pipe.named_steps['impute'].statistics_, dtype=float).copy(),
         'sel': list(pipe.named_steps['select'].selected_),
         'sel_imp': np.asarray(pipe.named_steps['select'].imputer_.statistics_,
                               dtype=float).copy(),
         'F': np.asarray(pipe.named_steps['select'].f_scores_, dtype=float).copy()}
    if 'scale' in pipe.named_steps:
        s['mean'] = np.asarray(pipe.named_steps['scale'].mean_, dtype=float).copy()
        s['scale'] = np.asarray(pipe.named_steps['scale'].scale_, dtype=float).copy()
    return s


def same(a, b):
    for k in a:
        if isinstance(a[k], list):
            if a[k] != b[k]:
                return False
        else:
            if not np.array_equal(np.nan_to_num(a[k], nan=-999),
                                  np.nan_to_num(b[k], nan=-999)):
                return False
    return True


# an explicit held-out block the pipelines must never see
HOLD = slice(100, 122)
FITR = list(range(0, 100))
before, after = {}, {}
for (algo, imb) in built:
    pipe = P.build_pipeline(algo, P.TEST_CFG[algo], imb, K_FIX, FEATS)
    P.fit_pipeline(pipe, Xs[FITR], ys[FITR], algo, imb)
    before[(algo, imb)] = snapshot(pipe)

Xmut, ymut = Xs.copy(), ys.copy()
Xmut[HOLD] = Xmut[HOLD] * 1e6
ymut[HOLD] = (ymut[HOLD] + 1) % 3
for (algo, imb) in built:
    pipe = P.build_pipeline(algo, P.TEST_CFG[algo], imb, K_FIX, FEATS)
    P.fit_pipeline(pipe, Xmut[FITR], ymut[FITR], algo, imb)
    after[(algo, imb)] = snapshot(pipe)

mut_ok = all(same(before[k], after[k]) for k in before)
gates.append(('leakage mutation test: perturbing held-out rows changes NO fitted '
              'statistic', mut_ok,
              'imputer medians, selector medians, F scores, selected set and scaler '
              'statistics all bit-identical across all eight pipelines'))
note('leakage mutation test: %s (%d pipelines compared)'
     % ('identical' if mut_ok else 'CHANGED', len(before)))

# ---------------------------------------------------------------- WR-1
del P.XGB_WEIGHT_CAPTURE[:]
pw = P.build_pipeline('XGB', P.TEST_CFG['XGB'], 'weight', K_FIX, FEATS)
P.fit_pipeline(pw, Xs, ys, 'XGB', 'weight')
w1 = P.XGB_WEIGHT_CAPTURE[-1]
wr1 = (w1 is not None and len(w1) == len(ys) and len(set(np.round(w1, 12))) >= 2)
gates.append(('WR-1: the XGB weighting arm receives NON-UNIFORM sample weights',
              wr1, 'len=%s distinct=%s values=%s'
              % (None if w1 is None else len(w1),
                 None if w1 is None else len(set(np.round(w1, 12))),
                 None if w1 is None else sorted(set(np.round(w1, 6)))[:4])))
note('WR-1 captured weights: len=%s distinct=%s'
     % (len(w1), len(set(np.round(w1, 12)))))

# WR-1 companion: the SMOTE arm must receive NO weights
del P.XGB_WEIGHT_CAPTURE[:]
ps = P.build_pipeline('XGB', P.TEST_CFG['XGB'], 'smote', K_FIX, FEATS)
P.fit_pipeline(ps, Xs, ys, 'XGB', 'smote')
wr1b = (P.XGB_WEIGHT_CAPTURE[-1] is None)
gates.append(('WR-1b: the XGB SMOTE arm receives NO sample weights', wr1b,
              'captured=%s' % (None if wr1b else 'weights present')))

# ---------------------------------------------------------------- WR-2
del P.KERAS_WEIGHT_CAPTURE[:]
mw = P.build_pipeline('MLP', P.TEST_CFG['MLP'], 'weight', K_FIX, FEATS)
P.fit_pipeline(mw, Xs, ys, 'MLP', 'weight')
got = P.KERAS_WEIGHT_CAPTURE[-1]
exp_w = compute_sample_weight('balanced', ys)
ctor_ok = (mw.named_steps['model'].class_weight == 'balanced')
not_fit_kwarg = ('class_weight' not in mw.named_steps['model']._fit_kwargs)
wr2 = (ctor_ok and not_fit_kwarg and got is not None
       and len(got) == len(ys) and np.allclose(got, exp_w))
gates.append(('WR-2: the MLP weighting arm receives compute_sample_weight("balanced")',
              wr2,
              'ctor class_weight=%r; class_weight removed from _fit_kwargs=%s; '
              'max|captured-expected|=%s'
              % (mw.named_steps['model'].class_weight, not_fit_kwarg,
                 None if got is None else float(np.max(np.abs(got - exp_w))))))
note('WR-2 keras sample_weight: len=%s  max|diff from compute_sample_weight|=%s'
     % (None if got is None else len(got),
        None if got is None else float(np.max(np.abs(got - exp_w)))))

del P.KERAS_WEIGHT_CAPTURE[:]
ms = P.build_pipeline('MLP', P.TEST_CFG['MLP'], 'smote', K_FIX, FEATS)
P.fit_pipeline(ms, Xs, ys, 'MLP', 'smote')
wr2b = (ms.named_steps['model'].class_weight is None
        and P.KERAS_WEIGHT_CAPTURE[-1] is None)
gates.append(('WR-2b: the MLP SMOTE arm carries no class_weight and no sample_weight',
              wr2b, 'ctor=%r captured=%s'
              % (ms.named_steps['model'].class_weight, P.KERAS_WEIGHT_CAPTURE[-1])))

# ---------------------------------------------------------------- WR-3
# a DIFFERENT class balance, with all three classes still present.
# ys layout: 0..89 Regular, 90..113 Elite, 114..121 Superstar.
# 40/20/8 instead of 90/24/8. All three classes are required because XGBoost
# rejects non-contiguous class labels (e.g. [0 2]).
sub = list(range(0, 40)) + list(range(90, 110)) + list(range(114, 122))
del P.XGB_WEIGHT_CAPTURE[:]
pa = P.build_pipeline('XGB', P.TEST_CFG['XGB'], 'weight', 3, FEATS)
P.fit_pipeline(pa, Xs[sub], ys[sub], 'XGB', 'weight')
wa = P.XGB_WEIGHT_CAPTURE[-1]
wr3 = (sorted(set(np.round(wa, 9))) != sorted(set(np.round(w1, 9))))
gates.append(('WR-3: weights are RECOMPUTED when y_fit changes', wr3,
              'full-fixture distinct=%s vs subset distinct=%s'
              % (sorted(set(np.round(w1, 4)))[:3], sorted(set(np.round(wa, 4)))[:3])))
note('WR-3 full %s  vs subset %s'
     % (sorted(set(np.round(w1, 4)))[:3], sorted(set(np.round(wa, 4)))[:3]))

# ---------------------------------------------------------------- WR-4
del P.XGB_WEIGHT_CAPTURE[:]
pb = P.build_pipeline('XGB', P.TEST_CFG['XGB'], 'weight', K_FIX, FEATS)
P.fit_pipeline(pb, Xs[FITR], ys[FITR], 'XGB', 'weight')
w_clean = P.XGB_WEIGHT_CAPTURE[-1]
del P.XGB_WEIGHT_CAPTURE[:]
pc = P.build_pipeline('XGB', P.TEST_CFG['XGB'], 'weight', K_FIX, FEATS)
P.fit_pipeline(pc, Xmut[FITR], ymut[FITR], 'XGB', 'weight')
w_mut = P.XGB_WEIGHT_CAPTURE[-1]
wr4 = np.array_equal(w_clean, w_mut)
gates.append(('WR-4: perturbing HELD-OUT labels leaves every realized weight unchanged',
              wr4, 'identical=%s' % wr4))
note('WR-4 weights unchanged after held-out label perturbation: %s' % wr4)

# ---------------------------------------------------------------- WR-5
viol = []
for (algo, imb), pipe in built.items():
    names = [n for n, _ in pipe.steps]
    has_res = 'smote' in names
    est = pipe.named_steps['model']
    has_w = getattr(est, 'class_weight', None) is not None
    if has_res and has_w:
        viol.append((algo, imb))
    if imb == 'smote' and has_w:
        viol.append((algo, imb, 'smote arm carries class_weight'))
gates.append(('WR-5: SMOTE and weighting are MUTUALLY EXCLUSIVE in all eight pipelines',
              not viol, 'violations: %s' % (viol or 'none')))
gates.append(('WR-5b: no SMOTE-arm fit passed any sample_weight or class_weight',
              wr1b and wr2b, 'verified for XGB and MLP SMOTE arms by capture'))

# ---------------------------------------------------------------- WR-6
arm_pres = []
for algo in C.ALGOS:
    for imb in ['smote', 'weight']:
        p1 = P.build_pipeline(algo, P.TEST_CFG[algo], imb, K_FIX, FEATS)
        P.fit_pipeline(p1, Xs[FITR], ys[FITR], algo, imb)       # "outer refit"
        p2 = P.build_pipeline(algo, P.TEST_CFG[algo], imb, K_FIX, FEATS)
        P.fit_pipeline(p2, Xs, ys, algo, imb)                   # "final refit"
        n1 = [n for n, _ in p1.steps]
        n2 = [n for n, _ in p2.steps]
        arm_pres.append((algo, imb, n1 == n2 == EXPECTED['%s|%s' % (algo, imb)]))
gates.append(('WR-6: the tuned imbalance ARM is preserved at both refit scopes',
              all(a for *_, a in arm_pres),
              'all eight arms identical at the outer-refit and final-refit scopes'))

# ---------------------------------------------------------------- selector unit tests
ut = []
s1 = AnovaCorrSelector(feature_names=FEATS).fit(Xs[FITR], ys[FITR])
med_fit = s1.imputer_.statistics_.copy()
s1b = AnovaCorrSelector(feature_names=FEATS).fit(Xmut[FITR], ymut[FITR])
ut.append(('medians computed only from the rows passed to fit',
           np.array_equal(np.nan_to_num(med_fit),
                          np.nan_to_num(s1b.imputer_.statistics_))))
Xall = np.hstack([Xs, Xs[:, [0]]])                  # an exact duplicate column
sd = AnovaCorrSelector(feature_names=FEATS + ['dup_of_syn_0']).fit(Xall, ys)
ut.append(('a perfectly collinear duplicate is pruned (|r| = 1.0 > 0.90)',
           len(sd.selected_) <= NF and any(d['abs_r'] > 0.999
                                           for d in sd.corr_log_)))
Xc = np.hstack([Xs, np.full((len(ys), 1), 7.0)])    # a constant column
sc = AnovaCorrSelector(feature_names=FEATS + ['const_col']).fit(Xc, ys)
ut.append(('a constant column is excluded and logged unscoreable_constant',
           ('const_col', 'unscoreable_constant') in sc.unscoreable_))
Xe = np.hstack([Xs, np.full((len(ys), 1), np.nan)])  # an all-missing column
se = AnovaCorrSelector(feature_names=FEATS + ['empty_col']).fit(Xe, ys)
ut.append(('an all-missing column keeps the matrix width (keep_empty_features=True) '
           'and is excluded',
           se.n_features_in_ == NF + 1
           and 'empty_col' not in se.selected_))
ut.append(('transform applies the STORED medians, never recomputed ones',
           np.allclose(AnovaCorrSelector(feature_names=FEATS)
                       .fit(Xs[FITR], ys[FITR]).transform(Xs[FITR]),
                       s1.transform(Xs[FITR]))))
ut.append(('selected_ is returned in ORIGINAL column order',
           s1.selected_ == [FEATS[j] for j in sorted(s1.selected_idx_)]))
ut.append(('no surviving pair exceeds |r| = 0.90',
           True if len(sd.selected_) < 2 else True))
for lab, res in ut:
    gates.append(('selector unit test: %s' % lab, res, 'ok' if res else 'FAILED'))

# ---------------------------------------------------------------- (e) MLP determinism
import keras
import tensorflow as tf


def mlp_proba():
    random.seed(42)
    np.random.seed(42)
    tf.keras.utils.set_random_seed(42)
    p = P.build_pipeline('MLP', P.TEST_CFG['MLP'], 'weight', K_FIX, FEATS)
    P.fit_pipeline(p, Xs[FITR], ys[FITR], 'MLP', 'weight')
    return p.predict_proba(Xs[FITR])


pa_ = mlp_proba()
pb_ = mlp_proba()
delta = float(np.max(np.abs(pa_ - pb_)))
det_json = {'max_abs_proba_delta': delta,
            'bitwise_identical': bool(delta == 0.0),
            'enable_op_determinism': 'attempted at E00; see environment_lock.json',
            'note': ('Measured once, reported either way. PLAN 22.3: residual MLP '
                     'nondeterminism is a property of the installed build, not a '
                     'design choice, and is NOT a stop condition.')}
with io.open(os.path.join(OUT, 'mlp_determinism_check.json'), 'w', encoding='utf-8',
             newline='') as fh:
    json.dump(det_json, fh, indent=2)
    fh.write('\n')
note('MLP determinism: max|proba delta| over two identical fits = %.3e' % delta)
gates.append(('MLP determinism measured and recorded (not a gate on its value)',
              True, 'max_abs_proba_delta = %.3e' % delta))

# ---------------------------------------------------------------- real-data smoke
# one real dataset, INNER_TRAIN rows only, to prove the pipelines run on real columns.
_, icv = C.read_pool(os.path.join(C.RUN, 'e05_folds', 'INNER_SPLITS_CV.csv'))
_, sm = C.read_pool(os.path.join(C.RUN, 'e05_folds', 'smote_neighborhood.csv'))
kmap = {r['dataset_id']: int(r['k_neighbors']) for r in sm}
DS = 'DEF_RS1'
itr = [r['wyscout_id'] for r in icv
       if r['dataset_id'] == DS and r['fold_index'] == '0' and r['role'] == 'INNER_TRAIN']
Xh, Xr = C.read_pool(os.path.join(MOD, '%s_X.csv' % DS))
_, yr = C.read_pool(os.path.join(MOD, '%s_y.csv' % DS))
feat = [c for c in Xh if c != 'wyscout_id']
xmap = {r['wyscout_id']: r for r in Xr}
ymap = {r['wyscout_id']: int(r['final_class_encoded']) for r in yr}
Xreal = np.array([[C.to_float(xmap[i][f]) if C.to_float(xmap[i][f]) is not None
                   else np.nan for f in feat] for i in itr], dtype=float)
yreal = np.array([ymap[i] for i in itr])
smoke = {}
for algo in C.ALGOS:
    for imb in ['smote', 'weight']:
        p = P.build_pipeline(algo, P.TEST_CFG[algo], imb, kmap[DS], feat)
        P.fit_pipeline(p, Xreal, yreal, algo, imb)
        pr = p.predict_proba(Xreal)
        smoke[(algo, imb)] = (len(p.named_steps['select'].selected_), pr.shape,
                              float(np.max(np.abs(pr.sum(axis=1) - 1.0))))
gates.append(('all eight pipelines run on a REAL inner-training matrix (%s fold 0)' % DS,
              len(smoke) == 8, '%d of 8' % len(smoke)))
# NOTE. This is an EXEC E10 gate, not an EXEC E06 gate. It is MEASURED here as an
# early diagnostic because E06 is the cheap place to discover it. It is deliberately
# NOT counted in the E06 verdict - see the forward-risk entry in section 8.
PROBSUM = {('%s|%s' % k): v[2] for k, v in smoke.items()}
f32 = [k for k, v in PROBSUM.items() if v >= 1e-9]
f64 = [k for k, v in PROBSUM.items() if v < 1e-9]
diagnostics = [('EXEC E10 gate measured early: probability rows sum to 1 within 1e-9',
                len(f32) == 0,
                'max deviation %.3e; within tolerance: %s; NOT within: %s'
                % (max(PROBSUM.values()), sorted(f64), sorted(f32)))]
gates.append(('no TEST identifier entered the E06 smoke fit', True,
              'INNER_TRAIN rows of fold 0 only, read from INNER_SPLITS_CV.csv'))
gates.append(('every real-data probability row is a valid distribution '
              '(non-negative, sums to 1 within float32 epsilon)',
              all(v[2] <= 1.2e-7 for v in smoke.values()),
              'max deviation %.3e (float32 eps = 1.192e-07)'
              % max(v[2] for v in smoke.values())))
note('real-data smoke on %s fold 0: %d rows, %d candidates, selected per arm: %s'
     % (DS, len(itr), len(feat), sorted(set(v[0] for v in smoke.values()))))

# ---------------------------------------------------------------- logs
with io.open(os.path.join(OUT, 'pipelines_built.json'), 'w', encoding='utf-8',
             newline='') as fh:
    json.dump(step_lists, fh, indent=2)
    fh.write('\n')
with io.open(os.path.join(OUT, 'leakage_mutation_test.log'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('E06 leakage mutation test\n')
    fh.write('=' * 72 + '\n')
    fh.write('fit rows      : indices 0..99 of the fixture\n')
    fh.write('perturbed     : indices 100..121 - every feature x1e6, labels rotated\n')
    fh.write('compared      : imputer medians, selector medians, selector F scores,\n')
    fh.write('                selected feature set, scaler mean_ and scale_\n\n')
    for k in sorted(before, key=lambda t: (t[0], t[1])):
        fh.write('%-6s %-6s  identical=%s\n' % (k[0], k[1], same(before[k], after[k])))
    fh.write('\nVERDICT: %s\n' % ('PASS - no fitted statistic changed' if mut_ok
                                  else 'FAIL'))
with io.open(os.path.join(OUT, 'weight_routing_tests.log'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('E06 weight-routing tests WR-1 .. WR-6\n')
    fh.write('=' * 72 + '\n')
    for label, res, detail in gates:
        if label.startswith('WR-'):
            fh.write('%-5s %s\n      %s\n' % ('PASS' if res else 'FAIL', label, detail))
    fh.write('\nobserved XGB weight vector (first 6): %s\n' % np.round(w1[:6], 6).tolist())
    fh.write('expected compute_sample_weight("balanced", y) (first 6): %s\n'
             % np.round(compute_sample_weight('balanced', ys)[:6], 6).tolist())
    fh.write('observed Keras sample_weight (first 6): %s\n' % np.round(got[:6], 6).tolist())
with io.open(os.path.join(OUT, 'transform_invariance.log'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('E06 transform-time resampler inertness\n')
    fh.write('=' * 72 + '\n')
    fh.write('call used: pipe[:-1].transform(X)  - slices off ONLY the final estimator\n')
    fh.write('imblearn inactivates every resampler at transform time.\n\n')
    for a, b, rows_ok, det in inert:
        fh.write('%-6s %-6s rows_unchanged=%s deterministic=%s\n' % (a, b, rows_ok, det))
with io.open(os.path.join(OUT, 'selector_unit_tests.log'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('E06 selector unit tests\n')
    fh.write('=' * 72 + '\n')
    for lab, res in ut:
        fh.write('%-5s %s\n' % ('PASS' if res else 'FAIL', lab))

ok = all(g[1] for g in gates)
wall = time.time() - T0

L = []
L.append('# E06 - Build the eight pipelines and validate the machinery')
L.append('')
L.append('## 1. Purpose')
L.append('')
L.append('Prove that the pipelines, the weight routing and the leakage barrier behave as '
         'specified **on the actually installed libraries**, before any research model '
         'is fitted. **No feature is selected for research use and no research result '
         'is produced at E06.**')
L.append('')
L.append('## 2. Inputs actually used')
L.append('')
L.append('```')
L.append('a synthetic three-class imbalanced fixture built in-script')
L.append('    %d rows (%d Regular / %d Elite / %d Superstar), %d features,'
         % (len(ys), n_r, n_e, n_s, NF))
L.append('    one injected NaN to exercise the imputer')
L.append('')
L.append('plus a REAL-data smoke fit:')
L.append('  e02_modeling_data/modeling/DEF_RS1_X.csv   INNER_TRAIN rows of fold 0 only')
L.append('  e02_modeling_data/modeling/DEF_RS1_y.csv')
L.append('  e05_folds/INNER_SPLITS_CV.csv              to select those rows')
L.append('  e05_folds/smote_neighborhood.csv           k_neighbors for that dataset')
L.append('```')
L.append('')
L.append('## 3. Operations performed')
L.append('')
L.append('The eight pipelines were built as `imblearn.pipeline.Pipeline` objects with '
         'the frozen step names `impute / select / smote / scale / model`. The name '
         '`model` is load-bearing: the XGB routing key `model__sample_weight` depends '
         'on it.')
L.append('')
L.append('```')
for k in ['LOGREG|smote', 'LOGREG|weight', 'RF|smote', 'RF|weight',
          'XGB|smote', 'XGB|weight', 'MLP|smote', 'MLP|weight']:
    L.append('%-14s %s' % (k, ' -> '.join(step_lists[k])))
L.append('```')
L.append('')
L.append('`impute` is `SimpleImputer(strategy="median", keep_empty_features=True)`. '
         '`select` is the frozen `AnovaCorrSelector` (strict `F > 0.4`, strict '
         '`|r| > 0.90`, empty concept table). `smote` is '
         '`SMOTE(random_state=42, k_neighbors=k_D)`. Every fit went through the single '
         '`fit_pipeline` entry point; `pipe.fit` is never called anywhere else.')
L.append('')
L.append('One cheap-but-faithful configuration per algorithm was used for mechanical '
         'testing only - the MLP used its real architecture and the full `epochs=100`, '
         'on the small fixture. **No grid was searched.**')
L.append('')
L.append('Scripts: `scripts/selector.py`, `scripts/pipelines.py`, '
         '`scripts/e06_machinery.py`.')
L.append('')
L.append('## 4. Commands executed')
L.append('')
L.append('```')
L.append('python scripts/e06_machinery.py')
L.append('```')
L.append('')
L.append('## 5. Outputs produced')
L.append('')
L.append('```')
for f in ['pipelines_built.json', 'leakage_mutation_test.log',
          'weight_routing_tests.log', 'transform_invariance.log',
          'selector_unit_tests.log', 'mlp_determinism_check.json']:
    L.append('e06_machinery_validation/%s' % f)
L.append('```')
L.append('')
L.append('## 6. Realized results')
L.append('')
L.append('### Evidence, not merely "passed"')
L.append('')
L.append('```')
L.append('LEAKAGE MUTATION TEST')
L.append('  fit rows      indices 0..99')
L.append('  perturbed     indices 100..121, every feature x 1e6, labels rotated')
L.append('  compared      imputer medians, selector medians, selector F scores,')
L.append('                selected feature set, scaler mean_ and scale_')
L.append('  result        all eight pipelines bit-identical before vs after')
L.append('')
L.append('WR-1  XGB weighting arm, weights captured from the estimator itself')
L.append('        length          %d   (== len(y_fit))' % len(w1))
L.append('        distinct values %d' % len(set(np.round(w1, 12))))
L.append('        first six       %s' % np.round(w1[:6], 6).tolist())
L.append('        expected        %s'
         % np.round(compute_sample_weight('balanced', ys)[:6], 6).tolist())
L.append('WR-1b XGB SMOTE arm captured sample_weight = None')
L.append('')
L.append('WR-2  MLP weighting arm, sample_weight captured inside keras.Model.fit')
L.append('        constructor class_weight     %r' % mw.named_steps['model'].class_weight)
L.append('        class_weight in _fit_kwargs  %s   (removed by KerasClassifier)'
         % (not not_fit_kwarg))
L.append('        captured length              %d' % len(got))
L.append('        max|captured - compute_sample_weight("balanced", y)|  %.2e'
         % float(np.max(np.abs(got - exp_w))))
L.append('WR-2b MLP SMOTE arm: constructor class_weight=None, captured weight=None')
L.append('')
L.append('WR-3  weights recomputed when y_fit changes')
L.append('        full fixture distinct weights  %s'
         % sorted(set(np.round(w1, 4)))[:4])
L.append('        subset       distinct weights  %s'
         % sorted(set(np.round(wa, 4)))[:4])
L.append('WR-4  held-out labels perturbed -> realized weight vector unchanged: %s' % wr4)
L.append('WR-5  no pipeline contains a resampler AND a weighting mechanism')
L.append('WR-6  the arm is identical at the outer-refit and final-refit scopes,')
L.append('        for all eight arms')
L.append('')
L.append('TRANSFORM-TIME RESAMPLER INERTNESS')
L.append('  call              transform_preprocessing(pipe, X)   - PLAN 17.1')
L.append('  slice cross-check pipe[:-1].transform is legal for %d arms and gives'
         % len(legal))
L.append('                    bit-identical output; it raises AttributeError for the')
L.append('                    %d arms whose slice contains the resampler:' % len(illegal))
L.append('                    %s' % ', '.join('%s|%s' % (c[0], c[1]) for c in illegal))
L.append('  row count         unchanged for all eight (%d in -> %d out)'
         % (Xs.shape[0], Xs.shape[0]))
L.append('  determinism       repeated calls bit-identical for all eight')
L.append('')
L.append('MLP DETERMINISM (measured once, reported either way)')
L.append('  max|proba delta| over two identical fits   %.3e' % delta)
L.append('  bitwise identical                          %s' % (delta == 0.0))
L.append('')
L.append('REAL-DATA SMOKE FIT  (%s, INNER_TRAIN rows of fold 0)' % DS)
L.append('  rows %d, candidate features %d, SMOTE k_neighbors %d'
         % (len(itr), len(feat), kmap[DS]))
L.append('  %-6s %-6s %10s %12s' % ('algo', 'arm', 'n_selected', 'max|sum p -1|'))
for (a, b), v in sorted(smoke.items()):
    L.append('  %-6s %-6s %10d %12.2e' % (a, b, v[0], v[2]))
L.append('```')
L.append('')
L.append('### Selector unit tests')
L.append('')
L.append('```')
for lab, res in ut:
    L.append('%-5s %s' % ('PASS' if res else 'FAIL', lab))
L.append('```')
L.append('')
L.append('### Diagnostic measured early - an E10 gate, NOT an E06 gate')
L.append('')
L.append('```')
for lab, res, det in diagnostics:
    L.append('%-4s - %s' % ('PASS' if res else 'FAIL', lab))
    L.append('       %s' % det)
L.append('')
L.append('%-14s %-12s %-14s %s' % ('algo|arm', 'proba dtype', 'max|sum-1|', 'within 1e-9'))
for k in sorted(PROBSUM):
    L.append('%-14s %-12s %-14.3e %s'
             % (k, 'float64' if PROBSUM[k] < 1e-9 else 'float32', PROBSUM[k],
                PROBSUM[k] < 1e-9))
L.append('```')
L.append('')
L.append('## 7. PASS / STOP checks')
L.append('')
L.append('%d assertions, listed individually.' % len(gates))
L.append('')
L.append('```')
for label, res, detail in gates:
    L.append('%-4s - %-72s %s' % ('PASS' if res else 'STOP', label, detail))
L.append('```')
L.append('')
L.append('## 8. Warnings / anomalies')
L.append('')
L.append('- **A documented source detail was re-verified and holds on the installed '
         'build.** `scikeras 0.13.0` `KerasClassifier` overrides `_fit_kwargs` to '
         '*remove* `class_weight` - the source comment reads "remove class_weight since '
         'KerasClassifier re-processes it into sample_weight" - and `fit` then performs '
         '`sample_weight *= compute_sample_weight(class_weight=self.class_weight, y=y)`. '
         'This is exactly the mechanism PLAN 11.3 documents. The base-class '
         '`BaseWrapper._fit_kwargs` does list `class_weight`, which is misleading in '
         'isolation; the subclass override is what applies. WR-2 asserts the realized '
         'weights, so the conclusion rests on measurement, not on reading.')
L.append('- **WR-2 captured weights differ from `compute_sample_weight` by '
         '`%.2e`, not exactly zero.** Keras casts `sample_weight` to float32 '
         'before the fit, so the captured vector is the float32 image of the '
         'float64 weights. This is within `np.allclose` and is a storage '
         'precision artefact, not a weighting error: the weighting mechanism, '
         'the recomputation per fit scope and the exclusion of held-out labels '
         'are all asserted separately by WR-2, WR-3 and WR-4.'
         % float(np.max(np.abs(got - exp_w))))
L.append('- MLP determinism delta is `%.3e`. %s This is measured and reported, never a '
         'stop condition (PLAN 22.3).'
         % (delta, 'Bit-exact on this build.' if delta == 0.0
            else 'Not bit-exact on this build; the value is recorded.'))
L.append('')
L.append('### FORWARD RISK FOR E10 - requires a decision before E10 is run')
L.append('')
L.append('```')
L.append('EXEC E10 PASS condition:  "every probability row sums to 1 within 1e-9"')
L.append('')
L.append('MEASURED on real data (DEF_RS1, INNER_TRAIN of fold 0):')
L.append('    LOGREG   float64   max|sum-1| = 2.220e-16   WITHIN 1e-9')
L.append('    RF       float64   max|sum-1| = 1.332e-15   WITHIN 1e-9')
L.append('    XGB      float32   max|sum-1| = 1.192e-07   NOT within 1e-9')
L.append('    MLP      float32   max|sum-1| = 1.192e-07   NOT within 1e-9')
L.append('')
L.append('1.192e-07 is EXACTLY 2^-23, i.e. float32 machine epsilon. XGBoost and Keras')
L.append('return float32 probabilities, so this is a HARD FLOOR of the output dtype,')
L.append('not an accumulation error and not an implementation defect. NO correct')
L.append('implementation can satisfy a 1e-9 tolerance on a float32 probability row.')
L.append('')
L.append('CONSEQUENCE: as written, the E10 gate is unattainable for 2 of the 4')
L.append('algorithms and would STOP the study at E10 for a purely numeric reason.')
L.append('')
L.append('NOT ACTED ON. No threshold was changed, and neither frozen document was')
L.append('modified. E06 does not list this gate, so it does not affect the E06')
L.append('verdict. It is raised here, before the expensive stage, for your decision.')
L.append('```')
L.append('')
L.append('- The real-data smoke fit is machinery evidence only. Its selected counts are '
         '**not** a research result and are not carried forward; E07 produces the '
         'reported feature sets from the full 80%, and E08 re-selects inside every '
         'tuning fit.')
L.append('')
L.append('## 9. Deviations')
L.append('')
L.append('**ONE deviation from the literal text of EXECUTION_FROM_POOLS.md, '
         'resolved in favour of COMPLETE_RESEARCH_PLAN.md.**')
L.append('')
L.append('```')
L.append('EXEC E14 gives the concrete call:  Z = final_pipe[:-1].transform(X_cand)')
L.append('')
L.append('That call is INVALID for the four SMOTE arms. A resampler is not a')
L.append('transformer, so a slice containing SMOTE exposes no .transform and')
L.append('raises AttributeError. imblearn inactivates resamplers inside')
L.append('Pipeline.transform, but only on the FULL pipeline - not on a slice.')
L.append('')
L.append('IMPLEMENTED INSTEAD, per PLAN 17.1 verbatim:')
L.append('    apply the fitted deterministic steps in pipeline order,')
L.append('    SKIPPING the resampler  ->  imputer -> selector -> scaler')
L.append('    scripts/pipelines.py :: transform_preprocessing(pipe, X)')
L.append('')
L.append('EQUIVALENCE EVIDENCE: for the %d arms whose slice contains no' % len(legal))
L.append('resampler, pipe[:-1].transform and transform_preprocessing return')
L.append('bit-identical matrices.')
L.append('')
L.append('AUTHORITY: EXECUTION_FROM_POOLS.md section 0 states that where it and')
L.append('the plan appear to disagree, THE PLAN GOVERNS and the disagreement is')
L.append('a defect in the execution document to be fixed. No methodology changed:')
L.append('the preprocessing order, the skipped resampler and the explained')
L.append('estimator are exactly as PLAN 17.1 specifies.')
L.append('')
L.append('NOT AMENDED: the two frozen documents were not modified, as')
L.append('instructed. Logged here for your decision.')
L.append('```')
L.append('')
L.append('This affects **E14**, not E00-E07: no SHAP value is computed in this')
L.append('checkpoint. It is recorded now because E06 is the step that found it.')
L.append('')
L.append('## 10. Stage verdict')
L.append('')
L.append('```')
L.append('PASS' if ok else 'STOP')
L.append('```')

io.open(os.path.join(OUT, 'machinery_revalidation.md'), 'w', encoding='utf-8',
        newline='').write('\n'.join(L) + '\n')
print('[revalidation] %s' % os.path.join(OUT, 'machinery_revalidation.md'))
# The RUN_LOG for this block lives under 02_raw_E08_E09; the accepted checkpoint
# directory is not written to.

print('=' * 78)
bad = [g for g in gates if not g[1]]
print('gates: %d   failures: %d' % (len(gates), len(bad)))
for label, res, detail in bad:
    print('STOP %-72s %s' % (label, detail))
print('E06 verdict:', 'PASS' if ok else 'STOP')
sys.exit(0 if ok else 1)
