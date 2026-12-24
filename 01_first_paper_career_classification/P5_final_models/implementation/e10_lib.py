# -*- coding: utf-8 -*-
"""E10 PHASE 1 - final tuning, final refit, AUDIT 09-A.  PRE-TEST ONLY.

This module CANNOT touch the sealed test set. It never reads a TEST row: the only
row ids it ever resolves are the TRAIN ids of SPLIT_MANIFEST.csv and the
INNER_TRAIN / INNER_VAL roles of INNER_SPLIT_FINAL.csv. `assert_no_test_ids` is
called on every id list this module slices, so a TEST id reaching it is a crash,
not a silent leak. Breaking the seal is the job of a separate module that runs
only after every pre-TEST gate has passed.

Procedure, exactly as frozen in EXECUTION_FROM_POOLS.md E10 (a)-(d):

  (a) X_cand = ALL candidate MODEL_FEATURE columns, TRAIN rows only - NOT Table B
      itr, iva = INNER_SPLIT_FINAL roles for that dataset (80/20, seed 42)

  (b) tune the IDENTICAL grid in the IDENTICAL frozen order as E08, scored the
      same way, with the same tie-break tuple:
          final_cfg = min over (-score, tie_break_key, grid_position)
      EVERY evaluated configuration is persisted - the hard pre-TEST gate.

  (c) final_pipe refitted on ALL TRAIN rows; the selector REFITS there.

  (d) AUDIT 09-A: the final pipeline's own selector output must equal E07's
      FINAL_SET[D] in members AND order, with a matching sha256.

Nothing from E09 influences anything here. The configuration comes from the
frozen final inner split alone.

The frozen machinery (selector.py, pipelines.py) and the frozen grids, tie-break
tuples, seeds and scoring come from the accepted E08 run and are imported, never
reimplemented.
"""
import csv
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ACAD = os.path.dirname(RUN)
E08RUN = os.path.join(ACAD, '02_raw_E08_E09')
E08SCRIPTS = os.path.join(E08RUN, 'scripts')
CKPT = os.path.join(ACAD, '01_execution_checkpoint_E00_E07')

for _p in (E08SCRIPTS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# e08_lib MUST be imported first: importing it puts the accepted checkpoint's
# scripts directory on sys.path, which is where `common` and `selector` live.
import e08_lib as L                                                  # noqa: E402
import common as C                                                   # noqa: E402
import pipelines as P                                                # noqa: E402

OUT = os.path.join(RUN, 'e10_final_models')
GRIDDIR = os.path.join(OUT, 'final_tuning_grid')
CKDIR = os.path.join(OUT, 'checkpoints')
MODELDIR = os.path.join(OUT, 'models')
LOGS = os.path.join(OUT, 'logs')
for _d in (OUT, GRIDDIR, CKDIR, MODELDIR, LOGS):
    if not os.path.isdir(_d):
        os.makedirs(_d)

ALGOS = ['LOGREG', 'RF', 'XGB', 'MLP']
MAX_FIT_ATTEMPTS = L.MAX_FIT_ATTEMPTS


# ========================================================== shard assignment
def all_units():
    """The 64 units in frozen dataset order, then frozen algorithm order."""
    return [(d, a) for d in C.DATASETS for a in ALGOS]


def shard_of_unit(nshard):
    """Deterministic COST-BALANCED assignment of the 64 units to `nshard` workers.

    A plain `index % nshard` is pathological here: the four algorithms cycle
    4-ways through the unit list, so with 4 shards every RF unit (1,440
    configurations each, 23,040 of the 32,000 fits) lands on ONE worker while
    another gets only the 128 LOGREG fits. That is the end-of-run imbalance the
    E08 block hit, present from the first minute.

    Instead: walk the units in descending grid cost - ties broken by the frozen
    (dataset, algorithm) order so the walk is total and reproducible - and give
    each to the currently lightest shard. Deterministic, stable across worker
    restarts for a fixed `nshard`, and therefore safe for the atomic resume
    contract: a unit always belongs to exactly one shard.

    SCHEDULING ONLY. Which worker runs a unit cannot change that unit's result:
    the grid, its order, the seeds, the final inner split and the tie-break are
    all frozen, and E08 output was proven byte-identical across concurrency
    levels 2 through 6.
    """
    units = all_units()
    order = sorted(range(len(units)),
                   key=lambda i: (-L.GRID_SIZE[units[i][1]], i))
    load = [0] * nshard
    assign = {}
    for i in order:
        s = min(range(nshard), key=lambda k: (load[k], k))
        assign[units[i]] = s
        load[s] += L.GRID_SIZE[units[i][1]]
    return assign


def units_for_shard(shard, nshard):
    """This shard's units, returned in the frozen unit order."""
    a = shard_of_unit(nshard)
    return [u for u in all_units() if a[u] == shard]


# ============================================================== frozen inputs
class FinalData(object):
    """The frozen E00-E07 artefacts E10 needs. Read-only. TRAIN rows only."""

    def __init__(self):
        self.d = L.Data()                     # X/y matrices, k_nb, split, TEST ids
        # TRAIN ids per dataset, from SPLIT_MANIFEST
        self.train = {}
        for (dsid, wid), sp in self.d.split.items():
            if sp == 'TRAIN':
                self.train.setdefault(dsid, set()).add(wid)
        # the FINAL inner split - read, never regenerated
        _, fi = C.read_pool(os.path.join(CKPT, 'e05_folds',
                                         'INNER_SPLIT_FINAL.csv'))
        self.final_inner = {}
        for r in fi:
            self.final_inner.setdefault(
                r['dataset_id'], {'INNER_TRAIN': [], 'INNER_VAL': []})
            self.final_inner[r['dataset_id']][r['role']].append(r['wyscout_id'])
        # E07 reported sets - used ONLY by AUDIT 09-A, never to drive selection
        self.e07_sets = json.load(io.open(
            os.path.join(CKPT, 'e07_feature_selection', 'final_feature_sets.json'),
            encoding='utf-8'))
        # feature_set_checksums.txt format, verified before relying on it:
        #     "<sha256>  <dataset_id>  n_selected=NN"
        # the digest comes FIRST. The digest is over the newline-joined SORTED
        # names (L.fset_checksum does the same), while final_feature_sets.json
        # stores each set in SELECTOR order - which is why AUDIT 09-A compares the
        # ORDERED list for membership-and-order and the digest separately.
        self.e07_checksums = {}
        for ln in io.open(os.path.join(CKPT, 'e07_feature_selection',
                                       'feature_set_checksums.txt'),
                          encoding='utf-8'):
            ln = ln.strip()
            if not ln or ln.startswith('#'):
                continue
            parts = ln.split()
            if len(parts) >= 2 and len(parts[0]) == 64:
                self.e07_checksums[parts[1]] = parts[0]

    # ---- the one guard that makes this module structurally pre-TEST
    def assert_no_test_ids(self, dsid, ids, where):
        bad = set(ids) & self.d.test.get(dsid, set())
        if bad:
            raise AssertionError(
                'SEAL VIOLATION at %s for %s: %d TEST id(s) reached a pre-TEST '
                'code path, e.g. %s' % (where, dsid, len(bad),
                                        sorted(bad)[:3]))

    def train_ids(self, dsid):
        ids = C.canonical_ids(self.train[dsid])
        self.assert_no_test_ids(dsid, ids, 'train_ids')
        return ids

    def inner_ids(self, dsid, role):
        ids = C.canonical_ids(self.final_inner[dsid][role])
        self.assert_no_test_ids(dsid, ids, 'inner_ids:%s' % role)
        return ids

    def slice(self, dsid, ids):
        self.assert_no_test_ids(dsid, ids, 'slice')
        return self.d.slice_ids(dsid, ids)


# ================================================================ unit record
def unit_name(dsid, algo):
    return '%s__%s' % (dsid, algo)


def ck_path(dsid, algo):
    return os.path.join(CKDIR, unit_name(dsid, algo) + '.json')


def done_path(dsid, algo):
    return os.path.join(CKDIR, unit_name(dsid, algo) + '.done')


def grid_path(dsid, algo):
    return os.path.join(GRIDDIR, '%s_%s_grid_results.csv' % (dsid, algo))


def write_atomic(path, text):
    tmp = path + '.tmp'
    with io.open(tmp, 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(tmp, path)


def hp_columns(algo):
    """The hyperparameter column names of this algorithm's grid, frozen order."""
    seen = []
    for _gpos, cfg, _imb in L.enumerate_grid(algo):
        for k in cfg:
            if k not in seen:
                seen.append(k)
    return seen


# ============================================================= ONE unit, E10
def run_unit(F, dsid, algo, log=None, heartbeat=None):
    """Execute ONE (dataset, algorithm) E10 pre-TEST unit, end to end.

    Returns the completion bundle. Writes the complete tuning grid, the fitted
    final pipeline and the checkpoint. NEVER reads a TEST row.
    """
    def say(m):
        if log:
            log(m)

    feat, _idx, _X, _y = F.d.matrix(dsid)
    n_cand = len(feat)
    k_nb = F.d.k_nb[dsid]

    tr_ids = F.train_ids(dsid)
    itr_ids = F.inner_ids(dsid, 'INNER_TRAIN')
    iva_ids = F.inner_ids(dsid, 'INNER_VAL')

    # the final inner split must partition exactly the TRAIN rows of this dataset
    assert set(itr_ids) | set(iva_ids) == set(tr_ids), (
        '%s: INNER_SPLIT_FINAL does not partition the TRAIN rows '
        '(inner %d + %d vs train %d)' % (dsid, len(itr_ids), len(iva_ids),
                                         len(tr_ids)))
    assert not (set(itr_ids) & set(iva_ids)), \
        '%s: final inner split overlaps' % dsid

    Xitr, yitr, _ = F.slice(dsid, itr_ids)
    Xiva, yiva, _ = F.slice(dsid, iva_ids)
    Xtr, ytr, tr_order = F.slice(dsid, tr_ids)

    # ---------------------------------------------------- (b) final tuning
    grid = L.enumerate_grid(algo)
    gsize = L.GRID_SIZE[algo]
    assert len(grid) == gsize, '%s grid is %d, expected %d' % (algo, len(grid),
                                                               gsize)
    hpcols = hp_columns(algo)
    scored, rows_out, failures = [], [], []

    for gpos, cfg, imb in grid:
        if heartbeat:
            heartbeat(dsid, algo, gpos, gsize)
        last = None
        for attempt in range(1, MAX_FIT_ATTEMPTS + 1):
            pipe = None
            try:
                L.seed_everything()
                pipe = P.build_pipeline(algo, cfg, imb, k_nb, feat)
                P.fit_pipeline(pipe, Xitr, yitr, algo, imb)
                proba = pipe.predict_proba(Xiva)
                s = L.macro_roc_auc_ovr(yiva, np.asarray(proba))
                sel = list(pipe.named_steps['select'].selected_)
                scored.append((-s, L.tie_break_key(algo, cfg, imb, gpos), gpos,
                               cfg, imb, s, tuple(sel)))
                row = {'dataset_id': dsid, 'algorithm': algo,
                       'grid_position': gpos,
                       'config_id': L.config_id(algo, gpos),
                       'imbalance': imb,
                       'inner_macro_roc_auc_ovr': '%.12f' % s,
                       'n_selected_in_this_fit': len(sel)}
                for c in hpcols:
                    row[c] = '' if c not in cfg else json.dumps(cfg[c]) \
                        if isinstance(cfg[c], (list, dict)) else cfg[c]
                rows_out.append(row)
                last = None
                break
            except Exception as exc:                     # noqa: BLE001
                last = exc
                if L._is_tf_init_memory_error(exc):
                    raise L.WorkerMustRestart(
                        'TF init MemoryError in %s %s cfg %d' % (dsid, algo, gpos))
                if attempt < MAX_FIT_ATTEMPTS and L.is_transient(exc):
                    import gc
                    del pipe
                    gc.collect()
                    continue
                raise
            finally:
                if algo == 'MLP':
                    try:
                        import keras
                        keras.backend.clear_session()
                    except Exception:
                        pass
        if last is not None:
            failures.append((gpos, '%s: %s' % (type(last).__name__, last)))

    assert len(scored) == gsize, \
        '%s %s: scored %d of %d configurations' % (dsid, algo, len(scored), gsize)
    assert not failures, '%s %s: %d configuration failures' % (dsid, algo,
                                                               len(failures))

    # ---- persist the COMPLETE grid: the hard pre-TEST gate
    cols = (['dataset_id', 'algorithm', 'grid_position', 'config_id', 'imbalance']
            + hpcols + ['inner_macro_roc_auc_ovr', 'n_selected_in_this_fit'])
    rows_out.sort(key=lambda r: int(r['grid_position']))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\n',
                       extrasaction='ignore')
    w.writeheader()
    for r in rows_out:
        w.writerow(r)
    write_atomic(grid_path(dsid, algo), buf.getvalue())
    say('  grid persisted: %d rows' % len(rows_out))

    # ---- winner, by the frozen total order
    scored.sort(key=lambda t: (t[0], t[1], t[2]))
    best = scored[0]
    best_score = best[5]
    n_tied = sum(1 for t in scored if t[5] == best_score)
    tie_break_needed = n_tied > 1
    tie_path = [{'config_id': L.config_id(algo, t[2]), 'imbalance': t[4],
                 'tie_break_key': [str(x) for x in t[1]]}
                for t in scored if t[5] == best_score][:6]
    final_cfg, final_imb, final_gpos = best[3], best[4], best[2]

    # ---------------------------------------------- (c) refit on ALL TRAIN rows
    L.seed_everything()
    final_pipe = P.build_pipeline(algo, final_cfg, final_imb, k_nb, feat)
    P.fit_pipeline(final_pipe, Xtr, ytr, algo, final_imb)
    selected_final = list(final_pipe.named_steps['select'].selected_)
    sha_final = L.fset_checksum(selected_final)

    est = final_pipe.named_steps.get('model')
    classes_ok = list(getattr(est, 'classes_', [])) == [0, 1, 2]

    # ------------------------------------------------------- (d) AUDIT 09-A
    e07 = F.e07_sets.get(dsid)
    if isinstance(e07, dict):
        e07 = e07.get('features') or e07.get('selected') or e07.get('set')
    e07 = list(e07 or [])
    members_match = (selected_final == e07)                  # members AND order
    sha_e07 = F.e07_checksums.get(dsid, '')
    checksum_match = (sha_final == sha_e07) if sha_e07 else None
    audit_pass = bool(members_match) and (checksum_match is not False)

    bundle = {
        'dataset_id': dsid, 'algorithm': algo,
        'position': dsid.split('_')[0],
        'horizon': dsid.split('_', 1)[1],
        'n_candidates': n_cand, 'grid_size': gsize,
        'n_configs_evaluated': len(scored), 'n_configs_failed': len(failures),
        'smote_k_neighbors': k_nb,
        'n_train': len(tr_ids), 'n_inner_train': len(itr_ids),
        'n_inner_val': len(iva_ids),
        'final_config_id': L.config_id(algo, final_gpos),
        'final_grid_position': final_gpos,
        'final_imbalance': final_imb,
        'final_hyperparameters': final_cfg,
        'final_inner_macro_roc_auc_ovr': best_score,
        'n_tied_at_top': n_tied, 'tie_break_needed': tie_break_needed,
        'tie_break_path': tie_path,
        'n_selected_final': len(selected_final),
        'selected_final': selected_final,
        'selected_final_sha256': sha_final,
        'n_selected_e07': len(e07),
        'e07_sha256': sha_e07,
        'audit_09A_members_match': bool(members_match),
        'audit_09A_checksum_match': checksum_match,
        'audit_09A_pass': audit_pass,
        'classes_is_0_1_2': classes_ok,
        'grid_rows_persisted': len(rows_out),
        'seed': 42,
    }
    return bundle, final_pipe
