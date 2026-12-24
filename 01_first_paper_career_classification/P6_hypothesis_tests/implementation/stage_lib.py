# -*- coding: utf-8 -*-
"""Shared read-only helpers for E11-E18.

Every stage from here on is analysis-only: no model is fitted, refitted, tuned,
reselected or re-evaluated, and TEST predictions are READ from the frozen E10
artefacts. This module therefore exposes readers and writers, a route vocabulary,
and the one guard that makes the cross-position prohibition mechanical.
"""
import csv
import glob
import hashlib
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ACAD = os.path.dirname(RUN)
CKPT = os.path.join(ACAD, '01_execution_checkpoint_E00_E07')
E08RUN = os.path.join(ACAD, '02_raw_E08_E09')
E10RUN = os.path.join(ACAD, '03_raw_E10')
E10OUT = os.path.join(E10RUN, 'e10_final_models')
E09OUT = os.path.join(E08RUN, 'e09_cv_results')
E08OUT = os.path.join(E08RUN, 'e08_outer_cv')

for _p in (os.path.join(E10RUN, 'scripts'), os.path.join(E08RUN, 'scripts'),
           os.path.join(CKPT, 'scripts'), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import common as C                                                   # noqa: E402

NEWLINE = chr(10)
HORIZONS = ['RS1', 'RS1_2', 'RS1_3', 'RS1_5']
POSITIONS = ['GK', 'DEF', 'MID', 'FWD']
ALGOS = ['LOGREG', 'RF', 'XGB', 'MLP']
CLASSES = ['Regular', 'Elite', 'Superstar']
CLASS_CODE = {'Regular': 0, 'Elite': 1, 'Superstar': 2}
CODE_CLASS = {0: 'Regular', 1: 'Elite', 2: 'Superstar'}
PCOL = {0: 'p_Regular', 1: 'p_Elite', 2: 'p_Superstar'}

# The frozen metric-route vocabulary (PLAN 14.3)
ROUTE_SINGLE_MODEL = '13.1'        # one model produced every probability
ROUTE_POOLED_HARD = '13.2.1'       # hard labels pooled across position models
ROUTE_STRAT_AUC = '13.2.2'         # position-stratified ROC AUC
ROUTE_STRAT_AP = '13.2.3'          # position-stratified average precision


# ============================================================ small utilities
def stage_dir(name):
    d = os.path.join(RUN, name)
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


def ensure(*parts):
    d = os.path.join(*parts)
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


def write_atomic(path, text):
    ensure(os.path.dirname(path))
    tmp = path + '.tmp'
    with io.open(tmp, 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    os.replace(tmp, path)


def wcsv(path, cols, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator=NEWLINE,
                       extrasaction='ignore')
    w.writeheader()
    for r in rows:
        w.writerow(r)
    write_atomic(path, buf.getvalue())
    return len(rows)


def rcsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


def sha256_file(path):
    h = hashlib.sha256()
    with io.open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def fnum(x):
    """Format a number for CSV: full precision, NaN as the literal nan."""
    if x is None:
        return ''
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if v != v:
        return 'nan'
    return '%.12g' % v


def ffull(x):
    """Round-trip-exact float formatting.

    `fnum` truncates to 12 significant digits, which is right for figures and
    human-facing tables but WRONG where an artefact must reproduce its source
    value exactly - E12's PASS condition is that every ranking value reproduces
    its Table D / D2 source. repr() of a Python float round-trips bit-exactly.
    """
    if x is None:
        return ''
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if v != v:
        return 'nan'
    return repr(v)


def dataset_id(position, horizon):
    return '%s_%s' % (position, horizon)


# ============================================================ frozen inputs
class Frozen(object):
    """Readers for every frozen upstream artefact E11-E18 may consult."""

    def __init__(self):
        self._pred = {}
        self._manifest = None
        self._e07 = None

    # ---- E04 split manifest
    @property
    def manifest(self):
        if self._manifest is None:
            self._manifest = rcsv(os.path.join(CKPT, 'e04_split',
                                               'SPLIT_MANIFEST.csv'))
        return self._manifest

    def test_rows(self, horizon=None):
        rr = [r for r in self.manifest if r['split'] == 'TEST']
        if horizon is not None:
            rr = [r for r in rr if r['horizon'] == horizon]
        return rr

    def test_ids(self, horizon):
        return set(r['wyscout_id'] for r in self.test_rows(horizon))

    def test_class_totals(self, horizon):
        t = {c: 0 for c in CLASSES}
        for r in self.test_rows(horizon):
            t[r['final_class']] += 1
        return t

    # ---- E10 frozen test predictions
    def predictions(self, position, horizon, algo):
        key = (position, horizon, algo)
        if key not in self._pred:
            p = os.path.join(E10OUT, 'predictions', '%s_%s_test_pred.csv'
                             % (dataset_id(position, horizon), algo))
            rows = rcsv(p)
            for r in rows:
                r['y_true'] = int(r['y_true'])
                r['y_pred'] = int(r['y_pred'])
                for k in ('p_Regular', 'p_Elite', 'p_Superstar'):
                    r[k] = float(r[k])
                r['_position'] = position
            self._pred[key] = rows
        return self._pred[key]

    # ---- E07 reported feature sets
    @property
    def e07_sets(self):
        if self._e07 is None:
            self._e07 = json.load(io.open(
                os.path.join(CKPT, 'e07_feature_selection',
                             'final_feature_sets.json'), encoding='utf-8'))
        return self._e07

    def e10_bundle(self, position, horizon, algo):
        return json.load(io.open(os.path.join(
            E10OUT, 'checkpoints', '%s__%s.json'
            % (dataset_id(position, horizon), algo)), encoding='utf-8'))


# =================================================== the cross-position guard
class CrossPositionViolation(Exception):
    """Raised when a probability vector spanning more than one position model is
    offered to a ranking metric. PLAN 14.3 forbids it; this makes it impossible
    rather than merely prohibited."""


def single_position_scores(rows, cls):
    """Return (y_binary, score) for ONE class from rows of ONE position model.

    The guard is the point of this function: if `rows` carries more than one
    distinct source position, no score vector is returned at all. Every
    route-13.2.2 and route-13.2.3 computation goes through here, so a pooled
    probability vector can never reach roc_auc_score or
    average_precision_score.
    """
    srcs = set(r.get('_position') for r in rows)
    if len(srcs) != 1:
        raise CrossPositionViolation(
            'a probability vector spanning %d position models (%s) was offered '
            'to a ranking metric; probabilities from different position-specific '
            'models are never comparable on one scale (PLAN 14.3)'
            % (len(srcs), sorted(str(s) for s in srcs)))
    yb = np.asarray([1 if r['y_true'] == cls else 0 for r in rows], dtype=int)
    score = np.asarray([r[PCOL[cls]] for r in rows], dtype=float)
    return yb, score


# =================================================== stage audit scaffolding
class Audit(object):
    """Collects one stage's assertions and writes them beside the stage."""

    def __init__(self, stage, title):
        self.stage = stage
        self.title = title
        self.rows = []

    def chk(self, label, cond, detail=''):
        ok = bool(cond)
        self.rows.append({'stage': self.stage, 'assertion': label,
                          'verdict': 'PASS' if ok else 'FAIL',
                          'detail': str(detail)[:400]})
        print('  %-5s %-74s %s' % ('PASS' if ok else 'FAIL', label[:74],
                                   str(detail)[:70]))
        return ok

    @property
    def ok(self):
        return all(r['verdict'] == 'PASS' for r in self.rows)

    @property
    def n_failed(self):
        return sum(1 for r in self.rows if r['verdict'] == 'FAIL')

    def write(self, outdir):
        wcsv(os.path.join(outdir, 'audit', '%s_AUDIT.csv' % self.stage),
             ['stage', 'assertion', 'verdict', 'detail'], self.rows)
        write_atomic(os.path.join(outdir, 'audit', '%s_AUDIT.json' % self.stage),
                     json.dumps({'stage': self.stage, 'title': self.title,
                                 'n_assertions': len(self.rows),
                                 'n_failed': self.n_failed,
                                 'all_pass': self.ok,
                                 'assertions': self.rows}, indent=2) + NEWLINE)
        print()
        print('%s AUDIT: %s  (%d assertions, %d failed)'
              % (self.stage, 'PASS' if self.ok else 'FAIL', len(self.rows),
                 self.n_failed))
        return self.ok


def inventory(outdir, skip=('logs',)):
    """Every file produced under a stage directory, with size and digest."""
    rows = []
    for p in sorted(glob.glob(os.path.join(outdir, '**', '*'),
                              recursive=True)):
        if not os.path.isfile(p):
            continue
        rel = os.path.relpath(p, outdir).replace('\\', '/')
        if rel.split('/')[0] in skip:
            continue
        rows.append({'path': rel, 'size_bytes': os.path.getsize(p),
                     'sha256': sha256_file(p)})
    return rows
