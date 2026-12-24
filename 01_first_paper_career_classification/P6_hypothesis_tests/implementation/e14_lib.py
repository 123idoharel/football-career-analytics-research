# -*- coding: utf-8 -*-
"""E14 SHAP - the per-cell worker library.  Nothing is fitted or refitted.

One atomic unit = one (dataset, algorithm) cell for ALGO in {RF, XGB, MLP}, 48
in total. A unit is accepted only when its `.done` marker is written, LAST,
after its bundle has been re-read and re-validated from disk.
"""
import io
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

OUT = S.stage_dir('e14_shap')
VALDIR = S.ensure(OUT, 'shap_values')
CKDIR = S.ensure(OUT, 'checkpoints')
for _d in ('tables', 'figures', 'audit', 'logs'):
    S.ensure(OUT, _d)

SHAP_ALGOS = ['RF', 'XGB', 'MLP']        # LOGREG is excluded (PLAN 17.2)
HARD_ATOL, HARD_RTOL = 1e-2, 1e-2        # AUDIT 13-B hard gate
DIAG_ATOL, DIAG_RTOL = 1e-6, 1e-5        # diagnostic band, warn only


def units():
    return [(d, a) for d in S.C.DATASETS for a in SHAP_ALGOS]


def ck_path(d, a):
    return os.path.join(CKDIR, '%s__%s.json' % (d, a))


def done_path(d, a):
    return os.path.join(CKDIR, '%s__%s.done' % (d, a))


def npz_path(d, a):
    return os.path.join(VALDIR, '%s_%s.npz' % (d, a))


# ====================================================== THE ONE GENERIC RULE
def transform_preprocessing(final_pipe, X):
    """Apply the ALREADY-FITTED deterministic preprocessing steps, in their
    fitted pipeline order, SKIPPING every resampler. Never refit. Never
    fit_resample. Stop before the estimator. One output row per input row.

    This is the generic rule for ALL EIGHT ARMS. A literal
    `final_pipe[:-1].transform(X)` is NOT legal for every pipeline shape:
    where the slice's last step is the sampler the attribute is absent and the
    call raises. Measured on the frozen pipelines, that is exactly RF|smote and
    XGB|smote - a property of the pipeline SHAPE, not of "the SMOTE arms" as a
    group, since MLP|smote and LOGREG|smote slice legally because a scaler
    follows the sampler.
    """
    Z = X
    skipped = []
    applied = []
    for name, step in final_pipe.steps:
        if step is final_pipe.steps[-1][1] and name == final_pipe.steps[-1][0]:
            break                                  # stop BEFORE the estimator
        if hasattr(step, 'fit_resample'):           # the resampler test
            skipped.append(name)
            continue
        Z = step.transform(Z)
        applied.append(name)
    return Z, applied, skipped


def selected_names(final_pipe):
    return list(final_pipe.named_steps['select'].selected_)


def run_unit(dsid, algo, log=None):
    """SHAP for ONE cell. Returns the completion bundle."""
    import joblib
    import shap

    def say(m):
        if log:
            log(m)

    t0 = time.time()
    pos, hor = dsid.split('_')[0], dsid.split('_', 1)[1]
    F = S.Frozen()
    pipe = joblib.load(os.path.join(S.E10OUT, 'models',
                                    '%s_%s.joblib' % (dsid, algo)))
    est = pipe.named_steps['model']

    # ---- rows: all candidates, canonical order, TRAIN and TEST
    import e10_lib as E10
    FD = E10.FinalData()
    feat, _idx, _X, _y = FD.d.matrix(dsid)
    tr_ids = FD.train_ids(dsid)
    te_ids = S.C.canonical_ids(FD.d.test[dsid])
    Xtr, _ytr, _ = FD.d.slice_ids(dsid, tr_ids)
    Xte, _yte, _ = FD.d.slice_ids(dsid, te_ids)
    assert not (set(tr_ids) & set(te_ids)), '%s: TRAIN/TEST overlap' % dsid

    # ---- the one generic rule, applied to both
    Ztr, applied, skipped = transform_preprocessing(pipe, Xtr)
    Zte, _a2, _s2 = transform_preprocessing(pipe, Xte)
    assert Ztr.shape[0] == Xtr.shape[0], 'row count changed in preprocessing'
    assert Zte.shape[0] == Xte.shape[0], 'row count changed in preprocessing'

    # ---- validation against the literal slice where that call IS legal
    slice_legal = hasattr(pipe[:-1], 'transform')
    slice_identical = None
    if slice_legal:
        ref = pipe[:-1].transform(Xte)
        slice_identical = bool(np.array_equal(np.asarray(ref),
                                              np.asarray(Zte)))
        assert slice_identical, (
            '%s|%s: the helper disagrees with the legal literal slice'
            % (dsid, algo))

    names = selected_names(pipe)
    assert Zte.shape[1] == len(names), (
        'final space is %d wide but the selector reports %d names'
        % (Zte.shape[1], len(names)))

    # ---- AUDIT 13-A, BEFORE any ranking or figure
    e07 = list(F.e07_sets.get(dsid) or [])
    members_order = (names == e07)
    import e08_lib as L8
    sha_ok = (L8.fset_checksum(names) == FD.e07_checksums.get(dsid))
    audit13a = bool(members_order and sha_ok)
    if not audit13a:
        raise AssertionError(
            'AUDIT 13-A FAILED for %s|%s: members_and_order=%s checksum=%s'
            % (dsid, algo, members_order, sha_ok))

    # ---- the explainer: the ESTIMATOR itself, never the pipeline
    import pandas as pd
    dtr = pd.DataFrame(np.asarray(Ztr, dtype=float), columns=names)
    dte = pd.DataFrame(np.asarray(Zte, dtype=float), columns=names)
    np.random.seed(42)
    explainer = shap.Explainer(est.predict_proba, dtr)
    sv = explainer(dte)
    values = np.asarray(sv.values)
    base = np.asarray(sv.base_values)
    if base.ndim == 1:
        base = np.tile(base.reshape(-1, 1), (1, values.shape[-1]))

    # ---- the resolved dispatch, recorded and never overridden
    masker = getattr(explainer, 'masker', None)
    mshape = getattr(getattr(masker, 'data', None), 'shape', None)
    reg = {'resolved_explainer_class': type(explainer).__name__,
           'masker_class': type(masker).__name__ if masker is not None else '',
           'masker_shape': str(tuple(mshape)) if mshape is not None else '',
           'background_rows': int(mshape[0]) if mshape is not None else '',
           'n_features': len(names),
           'max_evals': getattr(explainer, 'max_evals', ''),
           'npermutations': getattr(explainer, 'npermutations', '')}

    # ---- per-class importance
    imp = np.mean(np.abs(values), axis=0)            # (features, 3)
    assert imp.shape == (len(names), 3), 'importance shape %s' % (imp.shape,)

    # ---- AUDIT 13-B additivity
    recon = base + values.sum(axis=1)
    ref_p = np.asarray(est.predict_proba(dte), dtype=float)
    diff = np.abs(recon - ref_p)
    rel = diff / np.maximum(np.abs(ref_p), 1e-12)
    hard = bool(np.allclose(recon, ref_p, atol=HARD_ATOL, rtol=HARD_RTOL))
    diag = bool(np.allclose(recon, ref_p, atol=DIAG_ATOL, rtol=DIAG_RTOL))
    wi, wc = np.unravel_index(int(np.argmax(diff)), diff.shape)
    if not hard:
        raise AssertionError(
            'AUDIT 13-B HARD GATE FAILED for %s|%s: max_abs_diff=%.3e at row %d '
            'class %d (atol=rtol=%g)'
            % (dsid, algo, float(diff.max()), wi, wc, HARD_ATOL))

    # ---- persist the raw SHAP artefact for E15 and E16
    np.savez_compressed(npz_path(dsid, algo), values=values,
                        base_values=base,
                        feature_names=np.asarray(names, dtype=object),
                        row_ids=np.asarray(te_ids, dtype=object),
                        importance=imp)

    bundle = {
        'dataset_id': dsid, 'algorithm': algo, 'position': pos,
        'horizon': hor, 'n_features': len(names), 'feature_names': names,
        'n_train_rows': int(Xtr.shape[0]), 'n_test_rows': int(Xte.shape[0]),
        'preprocessing_applied': applied, 'resamplers_skipped': skipped,
        'literal_slice_legal': slice_legal,
        'helper_identical_to_literal_slice': slice_identical,
        'audit_13A_members_and_order': bool(members_order),
        'audit_13A_checksum': bool(sha_ok), 'audit_13A_pass': audit13a,
        'audit_13B_hard_gate_pass': hard,
        'audit_13B_diagnostic_band_pass': diag,
        'audit_13B_max_abs_diff': float(diff.max()),
        'audit_13B_max_rel_diff': float(rel.max()),
        'audit_13B_worst_row': int(wi), 'audit_13B_worst_class': int(wc),
        'explainer': reg,
        'importance_sum_total': float(imp.sum()),
        'wall_seconds': round(time.time() - t0, 2)}
    return bundle, imp, names
