# -*- coding: utf-8 -*-
"""AUDIT 07-A + prelaunch integrity assertions.

AUDIT 07-A proves two ways that E08 has NO dependency on the E07 selected sets:
  (a) a static scan of executable lines for E07 ARTEFACT names
  (b) a RUNTIME trace of every file opened during a complete research cell
"""
import builtins
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')

ART = [r'e07_feature_selection', r'final_feature_sets', r'feature_set_checksums',
       r'TABLE_B_final', r'anova_scores', r'ANOVA_SELECTIVITY', r'TABLE_A\.csv']

print('=' * 78)
print('AUDIT 07-A  -  E08 must not consume the E07 selected feature sets')
print('=' * 78)
static = []
for f in sorted(glob.glob(os.path.join(HERE, '*.py'))):
    if os.path.basename(f) in ('audit_07a.py', 'revalidate_machinery.py'):
        continue
    for i, line in enumerate(io.open(f, encoding='utf-8').read().split('\n'), 1):
        if line.strip().startswith('#'):
            continue
        for p in ART:
            if re.search(p, line, re.I):
                static.append({'file': os.path.basename(f), 'line': i,
                               'text': line.strip()[:120]})
print('(a) static: references to an E07 artefact in executable code : %d' % len(static))
for x in static:
    print('      %s:%d  %s' % (x['file'], x['line'], x['text']))

opened = []
_ro, _rio = builtins.open, io.open


def t_open(file, *a, **k):
    try:
        opened.append(os.path.abspath(str(file)))
    except Exception:
        pass
    return _ro(file, *a, **k)


def t_io(file, *a, **k):
    try:
        opened.append(os.path.abspath(str(file)))
    except Exception:
        pass
    return _rio(file, *a, **k)


import e08_lib as L
import common as C

builtins.open, io.open = t_open, t_io
D = L.Data()
b = L.run_cell(D, 'GK_RS1', 'LOGREG', 0, '.')
builtins.open, io.open = _ro, _rio

norm = [p.replace('\\', '/') for p in opened]
e07 = [p for p in norm if 'e07_feature_selection' in p]
ck = sorted(set(p.split('01_execution_checkpoint_E00_E07/')[-1]
                for p in norm if '01_execution_checkpoint_E00_E07' in p))
print('(b) runtime: distinct checkpoint files opened during a complete cell : %d'
      % len(ck))
for p in ck:
    print('      %s' % p)
print('(b) runtime: files opened under e07_feature_selection/ : %d' % len(e07))
ok07 = (not static and not e07)
print()
print('AUDIT 07-A : %s' % ('PASS' if ok07 else 'FAIL'))

print()
print('=' * 78)
print('PRELAUNCH INTEGRITY ASSERTIONS')
print('=' * 78)
D2, cells = L.all_cells()
A = []


def chk(lab, cond, detail=''):
    A.append({'assertion': lab, 'pass': bool(cond), 'detail': str(detail)})
    print('  %-4s %-62s %s' % ('PASS' if cond else 'FAIL', lab, detail))


# grids
tot = 0
for a in C.ALGOS:
    g = L.enumerate_grid(a)
    tot += len(g)
    chk('grid %s has exactly %d configurations' % (a, L.GRID_SIZE[a]),
        len(g) == L.GRID_SIZE[a], '%d' % len(g))
    chk('grid %s positions are 0..n-1 in frozen order' % a,
        [x[0] for x in g] == list(range(len(g))), 'ok')
    chk('grid %s contains BOTH imbalance arms' % a,
        set(x[2] for x in g) == {'smote', 'weight'}, 'ok')
chk('total configurations per tuning event == 2000', tot == 2000, tot)

# tie-breaks are a total order on every grid
for a in C.ALGOS:
    keys = [L.tie_break_key(a, cfg, imb, p) for p, cfg, imb in L.enumerate_grid(a)]
    chk('tie-break key is a TOTAL order on grid %s' % a,
        len(set(keys)) == len(keys), '%d distinct of %d' % (len(set(keys)), len(keys)))

# E05 assignments are LOADED, not regenerated
chk('E05 cv_plan loaded: K structure', sorted(set(D2.K.values())) == [8, 10],
    'K values %s' % sorted(set(D2.K.values())))
chk('E05 outer folds loaded for every (dataset, fold)',
    len(D2.outer) == sum(D2.K[d] for d in C.DATASETS), '%d fold entries' % len(D2.outer))
chk('E05 inner CV splits loaded for every (dataset, fold)',
    len(D2.inner) == len(D2.outer), '%d entries' % len(D2.inner))
chk('E05 SMOTE plan loaded for all 16 datasets', len(D2.k_nb) == 16,
    'k values %s' % sorted(set(D2.k_nb.values())))
chk('realized outer folds total 152', sum(D2.K[d] for d in C.DATASETS) == 152,
    sum(D2.K[d] for d in C.DATASETS))

# candidate counts are the horizon-specific figures
EXPECT = {'GK': [21, 29, 30, 30], 'DEF': [30, 39, 40, 40],
          'MID': [32, 40, 41, 41], 'FWD': [30, 38, 39, 39]}
bad = []
for p in C.POSITIONS:
    for j, h in enumerate(C.HORIZONS):
        feat, _, _, _ = D2.matrix('%s_%s' % (p, h))
        if len(feat) != EXPECT[p][j]:
            bad.append(('%s_%s' % (p, h), len(feat), EXPECT[p][j]))
chk('every dataset starts from its exact horizon-specific candidate count',
    not bad, 'mismatches: %s' % (bad or 'none'))

# TEST unreachable
tl = []
for dsid in C.DATASETS:
    te = D2.test.get(dsid, set())
    for f in range(D2.K[dsid]):
        for role in ('OUTER_TRAIN', 'OUTER_VAL'):
            if te & set(D2.outer[(dsid, f)][role]):
                tl.append((dsid, f, role))
        for role in ('INNER_TRAIN', 'INNER_VAL'):
            if te & set(D2.inner[(dsid, f)][role]):
                tl.append((dsid, f, role))
chk('TEST ids appear in NO outer or inner assignment, all 152 folds',
    not tl, 'violations: %d' % len(tl))

# plan reconciliation
fits = sum(L.GRID_SIZE[a] for _, a, _ in cells)
chk('research cells == 608', len(cells) == 608, len(cells))
chk('tuning fits == 304000', fits == 304000, fits)
chk('outer refits == 608', len(cells) == 608, len(cells))
chk('total fitted models == 304608', fits + len(cells) == 304608, fits + len(cells))

allok = all(x['pass'] for x in A) and ok07
out = {'audit_07a': {'static_artefact_references': len(static),
                     'runtime_e07_file_opens': len(e07),
                     'checkpoint_files_opened': ck,
                     'verdict': 'PASS' if ok07 else 'FAIL',
                     'method': 'static scan of executable lines for E07 artefact names '
                               'plus a runtime trace of every file opened during a '
                               'complete research cell'},
       'prelaunch_assertions': A,
       'all_pass': bool(allok)}
io.open(os.path.join(os.path.dirname(HERE), 'audit', 'PRELAUNCH_AUDIT.json'), 'w',
        encoding='utf-8', newline='').write(json.dumps(out, indent=2) + '\n')
print()
print('PRELAUNCH: %s  (%d assertions)' % ('ALL PASS' if allok else 'FAILURES PRESENT',
                                          len(A)))
sys.exit(0 if allok else 1)
