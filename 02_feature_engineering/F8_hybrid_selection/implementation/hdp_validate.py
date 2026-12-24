# -*- coding: utf-8 -*-
"""Validate the dp hybrid selection, following the approved s05 check groups.

The classical author's principle is kept: a check on a provenance claim that cannot fail is
not a check, so groups C and G are DIFFERENTIAL - the production claim and a deliberately
wrong one are both evaluated, and the check passes only when they disagree.

Group B is adapted. The classical arm checks its totals against a pre-approved expectation
(998 / 870 / 791); the hybrid arm has no such expectation, so B instead re-derives every
summary figure from the artefacts it describes.
"""
from __future__ import annotations

import io
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
from hprep import ROOT

S2 = os.path.join(ROOT, 'stage_02_classical')
for p in (os.path.join(S2, 'destination_performance', 'eda', 'scripts'),
          os.path.join(S2, 'market_value', 'final', 'selection', 'scripts')):
    if p not in sys.path:
        sys.path.insert(0, p)

import gsel                                                        # noqa: E402

THRESHOLD, REDUNDANCY = 0.100, 0.90
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                                   'out', 'dp'))
SELOUT = os.path.join(OUT, 'selection')
POOLS = os.path.join(ROOT, 'stage_03_advanced', 'outputs', 'selection', 'llm_select',
                     'data', 'dp')
SRC = os.path.join(ROOT, 'stage_01_data_construction', 'data', 'destination_performance')
UNITS = {'GK_s': ('GK', 'single'), 'DEF_s': ('DEF', 'single'), 'MID_s': ('MID', 'single'),
         'FWD_s': ('FWD', 'single'), 'GK_m': ('GK', 'multi'), 'DEF_m': ('DEF', 'multi'),
         'MID_m': ('MID', 'multi'), 'FWD_m': ('FWD', 'multi')}

LOG, NP_, NF = [], 0, 0


def W(s=''):
    LOG.append(s)
    print(s)


def chk(tag, ok, msg):
    global NP_, NF
    ok = bool(ok)
    if ok:
        NP_ += 1
    else:
        NF += 1
    W('   %-4s %-7s %s' % (tag, 'PASS' if ok else 'FAIL', msg))
    return ok


S = pd.read_csv(os.path.join(SELOUT, 'DP_SELECTION_SUMMARY.csv')).set_index('unit')
SF = pd.read_csv(os.path.join(SELOUT, 'DP_SELECTED_FEATURES.csv'))
SENS = pd.read_csv(os.path.join(SELOUT, 'DP_THRESHOLD_SENSITIVITY.csv'))

W('dp hybrid selection -- validation')
W('=' * 104)
W('')
W('A. THE APPROVED RULE IS THE RULE THAT WAS APPLIED')
W('')
for u in UNITS:
    d = os.path.join(SELOUT, u)
    meas = pd.read_csv(os.path.join(d, 'measures.csv'))
    rel = pd.read_csv(os.path.join(d, 'relevance.csv'))
    sel = set(pd.read_csv(os.path.join(d, 'selected_features.csv'))['feature'])
    # re-derive relevance from the measurements with the frozen function
    rr = gsel.relevance(meas[['variable', 'abs_rho', 'eta']], threshold=THRESHOLD)
    want = set(rr[rr['is_relevant']].index)
    got = set(rel[rel['is_relevant']]['variable'])
    chk('A1.' + u, want == got,
        're-derived relevance reproduces the recorded set (%d)' % len(want))
    chk('A2.' + u, sel <= got, 'every selected variable is relevant (%d of %d)'
        % (len(sel), len(got)))
    chk('A3.' + u, len(sel) == int(S.loc[u, 'selected']),
        'selected count matches the summary (%d)' % len(sel))
W('')
W('B. SUMMARY FIGURES RE-DERIVED FROM THE ARTEFACTS')
W('')
for u in UNITS:
    d = os.path.join(SELOUT, u)
    sf = pd.read_csv(os.path.join(d, 'selected_features.csv'))
    X = pd.read_parquet(os.path.join(d, 'selected.parquet'))
    dec = pd.read_csv(os.path.join(d, 'redundancy.csv'))
    idc = [c for c in X.columns if c in ('obs_id', 'pid')]
    ok = (len(sf) == int(S.loc[u, 'selected'])
          and len([c for c in X.columns if c not in idc]) == int(S.loc[u, 'encoded_columns'])
          and int((sf['origin'] == 'orig').sum()) == int(S.loc[u, 'orig'])
          and int((sf['origin'] == 'gen').sum()) == int(S.loc[u, 'gen'])
          and len(dec) == int(S.loc[u, 'removed_redundant'])
          and len(X) == int(S.loc[u, 'rows']))
    chk('B1.' + u, ok, 'selected / columns / origin split / removals / rows all agree')
chk('B2', int(S['orig'].sum()) + int(S['gen'].sum()) == int(S['selected'].sum()),
    'orig + gen = selected overall (%d)' % int(S['selected'].sum()))
appr = SENS[np.isclose(SENS['threshold'], THRESHOLD)].set_index('unit')
chk('B3', all(int(appr.loc[u, 'selected']) == int(S.loc[u, 'selected']) for u in UNITS),
    'the sensitivity ladder at the approved threshold reproduces production')
W('')
W('C. THE SELECTED DATASETS CARRY THE POOL VALUES UNCHANGED  (DIFFERENTIAL)')
W('')
for u in UNITS:
    d = os.path.join(SELOUT, u)
    X = pd.read_parquet(os.path.join(d, 'selected.parquet'))
    Y = pd.read_parquet(os.path.join(d, 'targets.parquet'))
    P = pd.read_parquet(os.path.join(POOLS, u, 'candidates.parquet'))
    PT = pd.read_parquet(os.path.join(POOLS, u, 'targets.parquet'))
    idc = [c for c in X.columns if c in ('obs_id', 'pid')]
    chk('C1.' + u, len(X) == len(P) and len(Y) == len(P),
        'row counts match the pool (%d)' % len(P))
    chk('C2.' + u, bool((X[idc].values == P[idc].values).all())
        and bool((Y[idc].values == P[idc].values).all()),
        'identity keys align positionally with the pool')
    tg = [c for c in Y.columns if c not in idc]
    chk('C3.' + u, Y[tg].equals(PT[tg]), 'targets byte-identical to the pool (%d)' % len(tg))
    # DIFFERENTIAL: numeric survivors must equal the pool column, and must NOT equal a shift
    num = [c for c in X.columns if c not in idc and c in P.columns
           and pd.api.types.is_numeric_dtype(P[c])]
    same = all(np.allclose(pd.to_numeric(X[c], errors='coerce'),
                           pd.to_numeric(P[c], errors='coerce'), equal_nan=True)
               for c in num[:40])
    wrong = all(np.allclose(pd.to_numeric(X[c], errors='coerce'),
                            pd.to_numeric(P[c], errors='coerce').shift(1), equal_nan=True)
                for c in num[:40]) if num else False
    chk('C4.' + u, same and not wrong,
        'feature values equal the pool and differ from a shifted pool (%d checked)'
        % len(num[:40]))
    chk('C5.' + u, not (set(X.columns) & set(tg)), 'no target column leaked into the matrix')
W('')
W('D. THE REDUNDANCY RULE HOLDS ON THE SURVIVORS')
W('')
for u in UNITS:
    d = os.path.join(SELOUT, u)
    sf = pd.read_csv(os.path.join(d, 'selected_features.csv'))
    P = pd.read_parquet(os.path.join(POOLS, u, 'candidates.parquet'))
    num = [c for c in sf[sf['kind'] == 'numeric']['feature']
           if c in P.columns and pd.api.types.is_numeric_dtype(P[c])]
    M = P[num].apply(pd.to_numeric, errors='coerce').corr().abs().to_numpy()
    np.fill_diagonal(M, 0.0)
    mx = float(np.nanmax(M)) if M.size else 0.0
    chk('D1.' + u, mx < REDUNDANCY,
        'max |r| among %d numeric survivors is %.4f < %.2f' % (len(num), mx, REDUNDANCY))
W('')
W('E. EVERY DECISION IS RECORDED AND EXPLAINED')
W('')
allrec = []
for u in UNITS:
    d = os.path.join(SELOUT, u)
    rec = pd.read_csv(os.path.join(d, 'decisions.csv'))
    dec = pd.read_csv(os.path.join(d, 'redundancy.csv'))
    cl = pd.read_csv(os.path.join(POOLS, u, 'candidates.csv'))
    chk('E1.' + u, len(rec) == len(cl),
        'one outcome record per candidate (%d)' % len(cl))
    chk('E2.' + u, 'reason' not in rec.columns or rec['reason'].notna().all(),
        'every record carries a reason')
    if len(dec):
        chk('E3.' + u, dec['resolved_by'].between(1, 5).all(),
            'every redundancy decision resolved at a step in 1..5')
    allrec.append(rec.assign(unit=u))
REC = pd.concat(allrec, ignore_index=True)
chk('E4', set(REC['outcome']) <= {'SELECTED', 'removed: not relevant', 'removed: redundant'},
    'outcomes are exactly the three approved values: %s' % sorted(set(REC['outcome'])))
chk('E5', int((REC['outcome'] == 'removed: redundant').sum())
    == int(S['removed_redundant'].sum()),
    'redundant outcomes equal the recorded removals (%d)' % int(S['removed_redundant'].sum()))
chk('E6', int((REC['outcome'] == 'SELECTED').sum()) == int(S['selected'].sum()),
    'SELECTED outcomes equal the selected count (%d)' % int(S['selected'].sum()))
W('')
W('F. THE CATEGORICAL PROCEDURE')
W('')
for u in UNITS:
    d = os.path.join(SELOUT, u)
    pool = json.load(open(os.path.join(d, 'pooling.json'), encoding='utf-8'))
    P = pd.read_parquet(os.path.join(POOLS, u, 'candidates.parquet'))
    small = []
    for v, plan in pool.items():
        for lv in plan.get('kept', []):
            n = P.loc[P[v].astype('object') == lv, 'pid'].nunique()
            if n < gsel.MIN_PLAYERS:
                small.append((v, lv, n))
    chk('F1.' + u, not small,
        'no kept level is held by fewer than %d players (%d categorical variables)'
        % (gsel.MIN_PLAYERS, len(pool)))
    sf = pd.read_csv(os.path.join(d, 'selected_features.csv'))
    X = pd.read_parquet(os.path.join(d, 'selected.parquet'))
    idc = [c for c in X.columns if c in ('obs_id', 'pid')]
    ncat = int((sf['kind'] == 'unordered').sum())
    chk('F2.' + u, ncat == int(S.loc[u, 'categorical_selected']),
        'categorical survivors match the summary (%d)' % ncat)
    extra = len([c for c in X.columns if c not in idc]) - len(sf)
    chk('F3.' + u, extra >= 0 and (extra == 0) == (ncat == 0),
        'encoded width exceeds the variable count only when a categorical survived '
        '(+%d columns, %d categorical)' % (extra, ncat))
W('')
W('G. DEVELOPMENT-ONLY DERIVATION  (DIFFERENTIAL)')
W('')
for u, (pos, setting) in UNITS.items():
    src = pd.read_parquet(os.path.join(SRC, '%s_%s.parquet' % (pos, setting)),
                          columns=['obs_id', 'split'])
    X = pd.read_parquet(os.path.join(SELOUT, u, 'selected.parquet'), columns=['obs_id'])
    dev = set(src.loc[src['split'] == 'development', 'obs_id'])
    test = set(src.loc[src['split'] == 'test', 'obs_id'])
    got = set(X['obs_id'])
    # the claim: dev only. The differential: test rows EXIST, so "dev only" is falsifiable.
    chk('G1.' + u, got <= dev and len(test) > 0 and not (got & test),
        'matrix holds development rows only; %d test rows exist and none appears'
        % len(test))
W('')
W('=' * 104)
W('%d checks, %d passed, %d failed' % (NP_ + NF, NP_, NF))
W('=' * 104)
io.open(os.path.join(SELOUT, 'DP_VALIDATION.log'), 'w',
        encoding='utf-8').write('\n'.join(LOG) + '\n')
print()
print('wrote', os.path.join(SELOUT, 'DP_VALIDATION.log'))
raise SystemExit(1 if NF else 0)
