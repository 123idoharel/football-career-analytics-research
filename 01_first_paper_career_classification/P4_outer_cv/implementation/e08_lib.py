# -*- coding: utf-8 -*-
"""E08 core library - frozen grids, tie-breaks, metrics, one research cell.

Reuses the E06-validated machinery from the accepted E00-E07 checkpoint:
    selector.AnovaCorrSelector
    pipelines.build_pipeline / fit_pipeline / transform_preprocessing
Nothing methodological is reimplemented here.
"""
import gc
import hashlib
import io
import json
import os
import random
import sys
import time

os.environ.setdefault('PYTHONHASHSEED', '42')
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
os.environ.setdefault('CUDA_VISIBLE_DEVICES', '-1')

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)                                  # 02_raw_E08_E09
ACADEMIC = os.path.dirname(RUN)
CKPT = os.path.join(ACADEMIC, '01_execution_checkpoint_E00_E07')
CKPT_SCRIPTS = os.path.join(CKPT, 'scripts')
for p in (CKPT_SCRIPTS, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np
import common as C                      # the accepted checkpoint's constants/helpers
import pipelines as P                   # the E06-validated machinery
from selector import AnovaCorrSelector  # noqa: F401  (used via the pipeline)

from sklearn.metrics import (average_precision_score, accuracy_score,
                             precision_recall_fscore_support, roc_auc_score)
from sklearn.preprocessing import label_binarize

SEED = 42
LABELS = [0, 1, 2]

# Bounded retry for TRANSIENT allocation failures only (see patch_retry.py rationale).
MAX_FIT_ATTEMPTS = 4
_TRANSIENT = ('bad_malloc', 'failed to allocate', 'unable to allocate',
              'out of memory', 'oom', 'resourceexhausted', 'memoryerror',
              'cannot allocate', 'bad allocation')


def is_transient(exc):
    blob = ('%s %s' % (type(exc).__name__, exc)).lower()
    return any(t in blob for t in _TRANSIENT)


class WorkerMustRestart(Exception):
    """Raised when the interpreter may be partially initialised (MemoryError during
    TensorFlow import/init). The worker abandons the cell and exits so a FRESH
    process restarts it from the beginning."""


def _is_tf_init_memory_error(exc):
    import traceback as _tb
    if not isinstance(exc, MemoryError):
        return False
    tb = ''.join(_tb.format_exception(type(exc), exc, exc.__traceback__))
    return ('tensorflow' in tb.lower() or 'keras' in tb.lower()
            or 'import' in tb.lower())

# ===================================================================== grids
# The literal nesting IS the frozen iteration order (EXEC E08). grid_position is the
# 0-based index in it. Nothing is trimmed, reordered or sub-sampled.
IMB = ['smote', 'weight']               # fixed order: SMOTE before weighting


def grid_logreg():
    for Cv in [0.01, 0.1, 1, 10]:
        for imb in IMB:
            yield {'C': Cv}, imb


def grid_rf():
    for n in [100, 200, 300, 400, 500]:
        for md in [None, 10, 20, 50]:
            for mss in [2, 5, 10]:
                for msl in [1, 2, 5]:
                    for mln in [10, 20, 25, 30]:
                        for imb in IMB:
                            yield {'n_estimators': n, 'max_depth': md,
                                   'min_samples_split': mss, 'min_samples_leaf': msl,
                                   'max_leaf_nodes': mln}, imb


def grid_xgb():
    for n in [100, 200, 300, 400, 500]:
        for lr in [0.01, 0.1, 0.3, 0.4]:
            for md in [3, 4, 5, 6]:
                for ss in [0.8, 0.9, 1.0]:
                    for imb in IMB:
                        yield {'n_estimators': n, 'learning_rate': lr,
                               'max_depth': md, 'subsample': ss}, imb


def grid_mlp():
    for hl in [[64], [128], [300], [128, 64], [300, 128], [300, 128, 64]]:
        for act in ['relu', 'tanh']:
            for bs in [16, 32, 64]:
                for imb in IMB:
                    yield ({'hidden_layers': list(hl), 'activation': act,
                            'batch_size': bs, 'epochs': 100}, imb)


GRIDS = {'LOGREG': grid_logreg, 'RF': grid_rf, 'XGB': grid_xgb, 'MLP': grid_mlp}
GRID_SIZE = {'LOGREG': 8, 'RF': 1440, 'XGB': 480, 'MLP': 72}


def enumerate_grid(algo):
    """(grid_position, cfg, imbalance) in the frozen order."""
    return [(i, cfg, imb) for i, (cfg, imb) in enumerate(GRIDS[algo]())]


# ================================================================ tie-breaks
DEPTH_RANK = {10: 0, 20: 1, 50: 2, None: 3}      # None ranks LAST, as deepest


def tie_break_key(algo, cfg, imb, pos):
    ir = 0 if imb == 'smote' else 1
    if algo == 'LOGREG':
        return (cfg['C'], ir, pos)
    if algo == 'RF':
        return (cfg['n_estimators'], cfg['max_leaf_nodes'],
                DEPTH_RANK[cfg['max_depth']], -cfg['min_samples_leaf'],
                -cfg['min_samples_split'], ir, pos)
    if algo == 'XGB':
        return (cfg['n_estimators'], cfg['max_depth'], ir, pos)
    if algo == 'MLP':
        return (sum(cfg['hidden_layers']), len(cfg['hidden_layers']), ir, pos)
    raise ValueError(algo)


def config_id(algo, pos):
    return '%s:%05d' % (algo, pos)


# =================================================================== metrics
def macro_roc_auc_ovr(y_true, y_proba):
    """The single frozen tuning objective (PLAN 13.1)."""
    return float(roc_auc_score(y_true, y_proba, multi_class='ovr',
                               average='macro', labels=LABELS))


def probability_integrity(y_proba, classes_):
    """The corrected frozen gate (EXEC E10, dtype-aware). NEVER mutates y_proba."""
    tol = max(1e-9, 10 * float(np.finfo(y_proba.dtype).eps))
    rs = np.abs(y_proba.sum(axis=1) - 1.0)
    return {
        'dtype': str(y_proba.dtype),
        'tol': tol,
        'all_finite': bool(np.all(np.isfinite(y_proba))),
        'min_ok': bool(np.all(y_proba >= -tol)),
        'max_ok': bool(np.all(y_proba <= 1.0 + tol)),
        'max_abs_rowsum_dev': float(rs.max()) if len(rs) else 0.0,
        'rowsum_ok': bool(np.all(rs <= tol)),
        'classes_ok': list(classes_) == LABELS,
        'classes_': [int(c) for c in classes_],
    }


def integrity_pass(d):
    return bool(d['all_finite'] and d['min_ok'] and d['max_ok']
                and d['rowsum_ok'] and d['classes_ok'])


def full_metrics(y_true, y_pred, y_proba):
    """All PLAN 14.2 metrics, per class and macro. Undefined -> NaN, never dropped."""
    out, undef = {}, []
    p, r, f, s = precision_recall_fscore_support(
        y_true, y_pred, labels=LABELS, average=None, zero_division=0)
    pm, rm, fm, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=LABELS, average='macro', zero_division=0)
    for i, c in enumerate(C.CLASSES):
        out['precision_%s' % c] = float(p[i])
        out['recall_%s' % c] = float(r[i])
        out['f1_%s' % c] = float(f[i])
        out['support_%s' % c] = int(s[i])
    out['precision_macro'] = float(pm)
    out['recall_macro'] = float(rm)
    out['f1_macro'] = float(fm)
    out['accuracy'] = float(accuracy_score(y_true, y_pred))

    # ROC AUC, OvR, from the SINGLE multiclass model's probabilities
    try:
        per = roc_auc_score(y_true, y_proba, multi_class='ovr', average=None,
                            labels=LABELS)
        for i, c in enumerate(C.CLASSES):
            out['roc_auc_%s' % c] = float(per[i])
    except Exception as e:
        for c in C.CLASSES:
            out['roc_auc_%s' % c] = float('nan')
        undef.append(('roc_auc', 'per_class', str(e)[:120]))
    try:
        out['roc_auc_macro'] = macro_roc_auc_ovr(y_true, y_proba)
    except Exception as e:
        out['roc_auc_macro'] = float('nan')
        undef.append(('roc_auc', 'macro', str(e)[:120]))

    # Average Precision, one-vs-rest
    Yb = label_binarize(y_true, classes=LABELS)
    for i, c in enumerate(C.CLASSES):
        if Yb[:, i].sum() == 0:
            out['average_precision_%s' % c] = float('nan')
            undef.append(('average_precision', c, 'no positives in this fold'))
        else:
            out['average_precision_%s' % c] = float(
                average_precision_score(Yb[:, i], y_proba[:, i]))
    try:
        out['average_precision_macro'] = float(
            average_precision_score(Yb, y_proba, average='macro'))
    except Exception as e:
        out['average_precision_macro'] = float('nan')
        undef.append(('average_precision', 'macro', str(e)[:120]))
    return out, undef


def fset_checksum(names):
    return hashlib.sha256('\n'.join(sorted(names)).encode('utf-8')).hexdigest()


# ===================================================================== data
def seed_everything():
    """PLAN 12.4: seeds re-set before each fit."""
    random.seed(SEED)
    np.random.seed(SEED)
    try:
        import tensorflow as tf
        tf.keras.utils.set_random_seed(SEED)
    except Exception:
        pass


class Data(object):
    """Loads the frozen E00-E07 artefacts. Read-only."""

    def __init__(self):
        mod = os.path.join(CKPT, 'e02_modeling_data', 'modeling')
        self.mod = mod
        _, man = C.read_pool(os.path.join(CKPT, 'e04_split', 'SPLIT_MANIFEST.csv'))
        self.split = {}
        self.test = {}
        for m in man:
            self.split[(m['dataset_id'], m['wyscout_id'])] = m['split']
            if m['split'] == 'TEST':
                self.test.setdefault(m['dataset_id'], set()).add(m['wyscout_id'])
        _, plan = C.read_pool(os.path.join(CKPT, 'e05_folds', 'cv_plan.csv'))
        self.K = {r['dataset_id']: int(r['K']) for r in plan}
        _, sm = C.read_pool(os.path.join(CKPT, 'e05_folds', 'smote_neighborhood.csv'))
        self.k_nb = {r['dataset_id']: int(r['k_neighbors']) for r in sm}
        _, of = C.read_pool(os.path.join(CKPT, 'e05_folds', 'OUTER_FOLDS.csv'))
        self.outer = {}
        for r in of:
            self.outer.setdefault((r['dataset_id'], int(r['fold_index'])),
                                  {'OUTER_TRAIN': [], 'OUTER_VAL': []})
            self.outer[(r['dataset_id'], int(r['fold_index']))][r['role']].append(
                r['wyscout_id'])
        _, ic = C.read_pool(os.path.join(CKPT, 'e05_folds', 'INNER_SPLITS_CV.csv'))
        self.inner = {}
        for r in ic:
            self.inner.setdefault((r['dataset_id'], int(r['fold_index'])),
                                  {'INNER_TRAIN': [], 'INNER_VAL': []})
            self.inner[(r['dataset_id'], int(r['fold_index']))][r['role']].append(
                r['wyscout_id'])
        self._cache = {}

    def matrix(self, dsid):
        if dsid in self._cache:
            return self._cache[dsid]
        Xh, Xr = C.read_pool(os.path.join(self.mod, '%s_X.csv' % dsid))
        _, yr = C.read_pool(os.path.join(self.mod, '%s_y.csv' % dsid))
        feat = [c for c in Xh if c != 'wyscout_id']
        ymap = {r['wyscout_id']: int(r['final_class_encoded']) for r in yr}
        idx, rows = {}, []
        for i, r in enumerate(Xr):
            idx[r['wyscout_id']] = i
            rows.append([C.to_float(r[f]) if C.to_float(r[f]) is not None
                         else np.nan for f in feat])
        X = np.asarray(rows, dtype=float)
        y = np.asarray([ymap[r['wyscout_id']] for r in Xr], dtype=int)
        self._cache[dsid] = (feat, idx, X, y)
        return self._cache[dsid]

    def slice_ids(self, dsid, ids):
        feat, idx, X, y = self.matrix(dsid)
        order = [idx[i] for i in C.canonical_ids(ids)]
        return X[order], y[order], [C.canonical_ids(ids)[k]
                                    for k in range(len(order))]


# ============================================================ one research cell
def run_cell(D, dsid, algo, fold, outdir, log=None, heartbeat=None):
    """Execute ONE (dataset_id, algorithm, outer_fold) unit, end to end.

    Returns the result bundle dict. Writes nothing - the caller persists.
    """
    t0 = time.time()
    pos, hor = C.split_dataset_id(dsid)
    K = D.K[dsid]
    k_nb = D.k_nb[dsid]
    feat, _, _, _ = D.matrix(dsid)

    otr_ids = D.outer[(dsid, fold)]['OUTER_TRAIN']
    ova_ids = D.outer[(dsid, fold)]['OUTER_VAL']
    itr_ids = D.inner[(dsid, fold)]['INNER_TRAIN']
    iva_ids = D.inner[(dsid, fold)]['INNER_VAL']

    # ---------------- hard leakage assertions (EXEC E08 / the task's list)
    tr_pool = set(i for (d, i), s in D.split.items() if d == dsid and s == 'TRAIN')
    te = D.test.get(dsid, set())
    leak = {
        'outer_disjoint': not (set(otr_ids) & set(ova_ids)),
        'outer_union_eq_train': set(otr_ids) | set(ova_ids) == tr_pool,
        'inner_disjoint': not (set(itr_ids) & set(iva_ids)),
        'inner_union_eq_outer_train': set(itr_ids) | set(iva_ids) == set(otr_ids),
        'test_x_outer_train': not (te & set(otr_ids)),
        'test_x_outer_val': not (te & set(ova_ids)),
        'test_x_inner_train': not (te & set(itr_ids)),
        'test_x_inner_val': not (te & set(iva_ids)),
    }
    if not all(leak.values()):
        raise AssertionError('LEAKAGE/FOLD INTEGRITY FAILURE %s %s f%d: %s'
                             % (dsid, algo, fold, leak))

    Xitr, yitr, _ = D.slice_ids(dsid, itr_ids)
    Xiva, yiva, _ = D.slice_ids(dsid, iva_ids)
    Xotr, yotr, _ = D.slice_ids(dsid, otr_ids)
    Xova, yova, ova_sorted = D.slice_ids(dsid, ova_ids)

    # ---------------- tuning: the COMPLETE grid on the inner split only
    plan = enumerate_grid(algo)
    assert len(plan) == GRID_SIZE[algo], 'grid size %d != %d' % (len(plan),
                                                                 GRID_SIZE[algo])
    scored, failures, retries = [], [], []
    for gpos, cfg, imb in plan:
        if heartbeat is not None:
            # monitoring metadata only: counters out, nothing in
            heartbeat(dsid, algo, fold, gpos, len(plan))
        ok_fit = False
        for attempt in range(1, MAX_FIT_ATTEMPTS + 1):
            pipe = None
            try:
                # seed_everything() imports TensorFlow, which can itself raise
                # MemoryError under host memory pressure; it must be INSIDE the
                # retry, not outside it (BUG-03).
                seed_everything()
                pipe = P.build_pipeline(algo, cfg, imb, k_nb, feat)
                P.fit_pipeline(pipe, Xitr, yitr, algo, imb)
                pr = pipe.predict_proba(Xiva)
                s = macro_roc_auc_ovr(yiva, pr)
                ok_fit = True
                break
            except Exception as e:
                last = e
                if _is_tf_init_memory_error(e):
                    raise WorkerMustRestart(
                        'MemoryError during TensorFlow/Keras import or init at %s '
                        '%s f%d config %s; abandoning the cell and restarting the '
                        'worker' % (dsid, algo, fold, config_id(algo, gpos)))
                if attempt < MAX_FIT_ATTEMPTS and is_transient(e):
                    # transient allocator failure: free memory and refit the
                    # IDENTICAL configuration. Deterministic, so the result cannot
                    # differ; only the allocation is retried.
                    retries.append({'grid_position': gpos, 'attempt': attempt,
                                    'error_type': type(e).__name__,
                                    'error': str(e)[:200]})
                    if pipe is not None:
                        del pipe
                    gc.collect()
                    try:
                        import keras
                        keras.backend.clear_session()
                    except Exception:
                        pass
                    time.sleep(3.0 * attempt)
                    continue
                break
        if not ok_fit:
            failures.append({'grid_position': gpos, 'config_id': config_id(algo, gpos),
                             'imbalance': imb, 'cfg': json.dumps(cfg, default=str),
                             'error_type': type(last).__name__,
                             'error': str(last)[:400],
                             'attempts': MAX_FIT_ATTEMPTS if is_transient(last) else 1})
            continue
        scored.append((-s, tie_break_key(algo, cfg, imb, gpos), gpos, cfg, imb, s,
                       list(pipe.named_steps['select'].selected_)))
        # Memory hygiene. Implementation only: the fitted pipeline has already been
        # scored and its selected set copied out, so releasing it cannot change any
        # recorded value. Keras graph state accumulates across fits, so the session is
        # cleared after EVERY MLP configuration rather than every 12th - a worker was
        # observed at 1.7 GB on a memory-constrained host.
        del pipe
        if algo == 'MLP':
            try:
                import keras
                keras.backend.clear_session()
            except Exception:
                pass
            gc.collect()
        elif (gpos % 200) == 199:
            gc.collect()

    if failures:
        # EXEC E08 / task: never silently compare a reduced grid.
        raise AssertionError(
            'GRID INCOMPLETE %s %s f%d: %d of %d configurations failed; first=%s'
            % (dsid, algo, fold, len(failures), len(plan), failures[0]))
    assert len(scored) == GRID_SIZE[algo]

    scored.sort(key=lambda t: (t[0], t[1], t[2]))
    best = scored[0]
    best_score = best[5]
    n_tied = sum(1 for t in scored if t[5] == best_score)
    tie_needed = n_tied > 1
    # tie-break path: the ordered keys of the tied candidates, best first
    tied = [t for t in scored if t[5] == best_score][:6]
    tie_path = [{'config_id': config_id(algo, t[2]), 'imbalance': t[4],
                 'tie_break_key': [str(v) for v in t[1]]} for t in tied]

    win_cfg, win_imb, win_pos = best[3], best[4], best[2]
    # The winner's INNER_TRAIN selected set is captured from the grid loop itself.
    # The imputer+selector sit BEFORE any resampler and are fitted on the same
    # INNER_TRAIN rows for every configuration, so selected_ is identical across the
    # whole grid; re-fitting the winner to recover it would be 1 redundant fit per
    # cell (608 total, 152 of them MLP) with provably identical output. Asserted
    # below rather than assumed.
    inner_selected = list(best[6])
    distinct_inner = set(tuple(t[6]) for t in scored)
    assert len(distinct_inner) == 1, (
        'selector output varied across the grid on identical INNER_TRAIN rows '
        '(%d distinct sets) - %s %s f%d' % (len(distinct_inner), dsid, algo, fold))

    # ---------------- refit the winner on the COMPLETE OUTER_TRAIN
    seed_everything()
    final = P.build_pipeline(algo, win_cfg, win_imb, k_nb, feat)
    P.fit_pipeline(final, Xotr, yotr, algo, win_imb)
    outer_selected = list(final.named_steps['select'].selected_)

    # ---------------- ONE evaluation of OUTER_VAL
    y_pred = final.predict(Xova)
    y_proba = final.predict_proba(Xova)
    integ = probability_integrity(np.asarray(y_proba),
                                  final.named_steps['model'].classes_)
    if not integrity_pass(integ):
        raise AssertionError('PROBABILITY INTEGRITY FAILURE %s %s f%d: %s'
                             % (dsid, algo, fold, integ))
    met, undef = full_metrics(yova, y_pred, np.asarray(y_proba))

    return {
        'dataset_id': dsid, 'position': pos, 'horizon': hor, 'algorithm': algo,
        'outer_fold': fold, 'fold_label': 'fold_%02d' % (fold + 1), 'K': K,
        'n_outer_train': len(otr_ids), 'n_outer_val': len(ova_ids),
        'n_inner_train': len(itr_ids), 'n_inner_val': len(iva_ids),
        'n_candidates': len(feat),
        'grid_size': GRID_SIZE[algo], 'n_configs_evaluated': len(scored),
        'selector_invariant_across_grid': True,
        'n_configs_failed': len(failures),
        'n_transient_retries': len(retries),
        'transient_retries': retries[:50],
        'smote_k_neighbors': k_nb,
        'winning_config_id': config_id(algo, win_pos),
        'winning_grid_position': win_pos,
        'winning_imbalance': win_imb,
        'winning_hyperparameters': win_cfg,
        'winning_inner_macro_roc_auc_ovr': best_score,
        'n_tied_at_top': n_tied, 'tie_break_needed': tie_needed,
        'tie_break_path': tie_path,
        'inner_selected_features': inner_selected,
        'inner_selected_checksum': fset_checksum(inner_selected),
        'n_inner_selected': len(inner_selected),
        'outer_selected_features': outer_selected,
        'outer_selected_checksum': fset_checksum(outer_selected),
        'n_outer_selected': len(outer_selected),
        'metrics': met,
        'undefined_metrics': undef,
        'probability_integrity': integ,
        'leakage_assertions': leak,
        'outer_val_ids': ova_sorted,
        'y_true': [int(v) for v in yova],
        'y_pred': [int(v) for v in y_pred],
        'wall_seconds': time.time() - t0,
        'seed': SEED,
    }


def all_cells():
    """The frozen execution plan: dataset order, algorithm order, ascending fold."""
    D = Data()
    out = []
    for dsid in C.DATASETS:
        for algo in C.ALGOS:
            for f in range(D.K[dsid]):
                out.append((dsid, algo, f))
    return D, out
