# -*- coding: utf-8 -*-
"""
s05 -- validate the frozen selection.

Groups C and G are DIFFERENTIAL tests: a check on a provenance claim that cannot fail is not a
check, so the production rule and a deliberately wrong one are both evaluated and the test passes
only when they disagree.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.dirname(HERE)
DPROOT = os.path.dirname(SEL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(DPROOT, 'eda', 'scripts'))
MVSEL = os.path.join(os.path.dirname(DPROOT), 'market_value', 'final', 'selection', 'scripts')
sys.path.insert(0, MVSEL)

import numpy as np
import pandas as pd

import _dp as D
import gsel

THRESHOLD, REDUNDANCY = 0.100, 0.90
EXPECTED = dict(candidates=998, relevant=870, selected=791)   # the APPROVED expectation

M = pd.read_csv(os.path.join(SEL, 'evidence', 's01_measures.csv'))
S = pd.read_csv(os.path.join(SEL, 'selected', 'SELECTION_SUMMARY.csv')).set_index(
    ['pos', 'setting'])
REC = pd.read_csv(os.path.join(SEL, 'selected', 'SELECTION_REGISTRY.csv'))
DEC = pd.read_csv(os.path.join(SEL, 'evidence', 's04_redundancy_decisions.csv'))
POOL = pd.read_csv(os.path.join(SEL, 'selected', 'CATEGORICAL_POOLING.csv'))
ENC = pd.read_csv(os.path.join(SEL, 'selected', 'ENCODING.csv'))

OUT, NP_, NF = [], 0, 0


def W(s=''):
    OUT.append(s)
    print(s)


def chk(tag, ok, msg):
    global NP_, NF
    ok = bool(ok)
    if ok:
        NP_ += 1
    else:
        NF += 1
    W('   [%s] %-13s %s' % ('PASS' if ok else 'FAIL', tag, msg))


def is_cat(c):
    return c in set(D.CATEGORICAL) or (c.endswith('_s1') and c[:-3] in set(D.CATEGORICAL))


def fe(pos, setting):
    return pd.read_parquet(os.path.join(DPROOT, 'final', 'data',
                                        'DP_%s_%s.parquet' % (pos, setting)))


def sl(pos, setting):
    return pd.read_parquet(os.path.join(SEL, 'data', 'DPSEL_%s_%s.parquet' % (pos, setting)))


def picked(pos, setting):
    f = os.path.join(SEL, 'selected', '%s_%s_selected.txt' % (pos, setting))
    return [c for c in io.open(f, encoding='utf-8').read().split('\n') if c]


def cands(pos, setting):
    f = os.path.join(DPROOT, 'final', 'inputs', '%s_%s_inputs.txt' % (pos, setting))
    return [c for c in io.open(f, encoding='utf-8').read().split('\n') if c]


PAIRS = [(p, s) for s in ('single', 'multi') for p in D.POS]

W('s05 -- validation of the frozen selection')
W('=' * 112)
W('')
W('A. THE APPROVED RULE IS THE RULE THAT WAS APPLIED')
W('')
for pos, setting in PAIRS:
    m = M[(M.setting == setting) & (M['pos'] == pos)]
    best = m.groupby('variable').agg(r=('abs_rho', 'max'), e=('eta', 'max'))
    want = {v for v in best.index
            if (np.isfinite(best.loc[v, 'r']) and best.loc[v, 'r'] >= THRESHOLD)
            or (np.isfinite(best.loc[v, 'e']) and best.loc[v, 'e'] >= THRESHOLD)}
    got = set(REC[(REC['pos'] == pos) & (REC.setting == setting)
                  & (REC.outcome != 'removed: not relevant')].variable)
    chk('A1.%s.%s' % (pos, setting[:3]), want == got,
        'relevance recomputed independently reproduces the %d relevant variables' % len(want))
    sel = set(picked(pos, setting))
    chk('A2.%s.%s' % (pos, setting[:3]), sel <= got,
        'every selected variable passed the relevance step')
    rec_sel = set(REC[(REC['pos'] == pos) & (REC.setting == setting)
                      & (REC.outcome == 'SELECTED')].variable)
    chk('A3.%s.%s' % (pos, setting[:3]), sel == rec_sel,
        'the selected list agrees with the registry (%d variables)' % len(sel))
W('')

W('B. DIMENSIONS AGAINST THE APPROVED EXPECTATION')
W('')
chk('B1', int(S.candidates.sum()) == EXPECTED['candidates'],
    'candidates = %d (approved %d)' % (S.candidates.sum(), EXPECTED['candidates']))
chk('B2', int(S.relevant.sum()) == EXPECTED['relevant'],
    'relevant   = %d (approved %d)' % (S.relevant.sum(), EXPECTED['relevant']))
chk('B3', int(S.selected.sum()) == EXPECTED['selected'],
    'selected   = %d (approved %d)' % (S.selected.sum(), EXPECTED['selected']))
for pos, setting in PAIRS:
    r = S.loc[(pos, setting)]
    chk('B4.%s.%s' % (pos, setting[:3]),
        len(picked(pos, setting)) == r.selected
        and r.raw + r.engineered + r.historical == r.selected,
        '%d selected = %d raw + %d engineered + %d historical'
        % (r.selected, r.raw, r.engineered, r.historical))
W('')

W('C. THE SELECTED DATASETS CARRY THE APPROVED VALUES UNCHANGED')
W('')
for pos, setting in PAIRS:
    f, s = fe(pos, setting), sl(pos, setting)
    sel = picked(pos, setting)
    tg = list(D.targets(pos, setting))
    chk('C1.%s.%s' % (pos, setting[:3]), len(f) == len(s),
        'all %d rows preserved, test split included' % len(s))
    same = all(np.allclose(D.num(f[c]), D.num(s[c]), equal_nan=True, rtol=0, atol=0)
               if f[c].dtype.kind in 'fc'
               else np.array_equal(f[c].astype(str).to_numpy(), s[c].astype(str).to_numpy())
               for c in sel)
    chk('C2.%s.%s' % (pos, setting[:3]), same,
        'all %d selected features bit-identical to the engineering stage' % len(sel))
    chk('C3.%s.%s' % (pos, setting[:3]),
        all(np.allclose(D.num(f[c]), D.num(s[c]), equal_nan=True, rtol=0, atol=0) for c in tg)
        and (f['split'].to_numpy() == s['split'].to_numpy()).all(),
        'all %d targets and the split assignment bit-identical' % len(tg))
    #  DIFFERENTIAL: the selected frame must NOT still carry the removed candidates
    removed = [c for c in cands(pos, setting) if c not in set(sel)]
    chk('C4.%s.%s' % (pos, setting[:3]),
        bool(removed) and not any(c in s.columns for c in removed),
        'the %d removed candidates are absent -- the selection is binding' % len(removed))
    proh = [c for c in D.prohibited(pos) if c in set(sel)]
    chk('C5.%s.%s' % (pos, setting[:3]), not proh,
        'no prohibited destination-outcome column was selected')
    del f, s
W('')

W('D. THE REDUNDANCY RULE HOLDS ON THE SURVIVORS')
W('')
for pos, setting in PAIRS:
    f = fe(pos, setting)
    dev = f[f['split'] == 'development']
    num = [c for c in picked(pos, setting) if not is_cat(c)]
    X = dev[num].apply(pd.to_numeric, errors='coerce')
    R = X.corr(method='pearson').to_numpy()
    np.fill_diagonal(R, 0.0)
    mx = float(np.nanmax(np.abs(R))) if len(num) > 1 else 0.0
    chk('D1.%s.%s' % (pos, setting[:3]), mx < REDUNDANCY,
        'no surviving pair reaches |r| >= %.2f (max %.4f)' % (REDUNDANCY, mx))
    del f, dev, X
W('')

W('E. EVERY DECISION IS RECORDED AND EXPLAINED')
W('')
for pos, setting in PAIRS:
    r = REC[(REC['pos'] == pos) & (REC.setting == setting)]
    chk('E1.%s.%s' % (pos, setting[:3]),
        len(r) == len(cands(pos, setting)) and r.variable.is_unique,
        'the registry holds one row for each of %d candidates' % len(r))
    chk('E2.%s.%s' % (pos, setting[:3]), r.reason.notna().all() and (r.reason != '').all(),
        'every candidate carries a stated reason')
chk('E3', set(REC.outcome) <= {'SELECTED', 'removed: not relevant', 'removed: redundant'},
    'outcomes are exactly the three the procedure can produce: %s'
    % ', '.join(sorted(set(REC.outcome))))
chk('E4', len(DEC) > 0 and DEC.resolved_by.between(1, 5).all(),
    'all %d redundancy decisions resolved by steps 1-5 of the approved rule' % len(DEC))
chk('E5', int((REC.outcome == 'removed: redundant').sum()) == len(DEC),
    '%d redundant removals match %d recorded pairwise decisions'
    % (int((REC.outcome == 'removed: redundant').sum()), len(DEC)))
W('')

W('F. THE CATEGORICAL PROCEDURE')
W('')
for _, r in POOL.iterrows():
    f = fe(r['pos'], r.setting)
    dev = f[f['split'] == 'development']
    kept = [x for x in str(r.kept_levels).split(' | ') if x and x != 'nan']
    small = [lv for lv in kept if dev.loc[dev[r.variable].astype(str) == lv, 'pid'].nunique()
             < gsel.MIN_PLAYERS]
    chk('F1.%s.%s' % (r['pos'], r.setting[:3]), not small,
        '%s: every kept level is held by >= %d players (%d kept, %d pooled)'
        % (r.variable, gsel.MIN_PLAYERS, r.n_kept, r.n_pooled))
    del f, dev
if len(ENC):
    #  `ENC.columns` is the DataFrame's column index -- the encoded width is `ENC['columns']`
    width = ENC['columns']
    chk('F2', bool((width == (ENC['levels'] - 1).clip(lower=1)).all()),
        'every encoding drops one level as the reference category')
    chk('F3', int(S.encoded_columns.sum()) == int(S.selected.sum()) + int((width - 1).sum()),
        '%d selected variables become %d model-ready columns'
        % (S.selected.sum(), S.encoded_columns.sum()))
sel_cats = {(p, s, v) for p, s in PAIRS for v in picked(p, s) if is_cat(v)}
enc_cats = set(map(tuple, ENC[['pos', 'setting', 'variable']].to_numpy())) if len(ENC) else set()
chk('F4', int(S.categorical_selected.sum()) == len(sel_cats) and sel_cats == enc_cats,
    '%d categorical variables selected, all with an encoding defined'
    % int(S.categorical_selected.sum()))
W('')

W('G. DEVELOPMENT-ONLY DERIVATION (DIFFERENTIAL)')
W('')
for pos, setting in PAIRS:
    f = fe(pos, setting)
    dev = f[f['split'] == 'development']
    tg = list(D.targets(pos, setting))[0]
    v = [c for c in picked(pos, setting) if not is_cat(c)][0]
    a = abs(D.spearman(D.num(dev[v]), D.num(dev[tg]))[0])
    b = abs(D.spearman(D.num(f[v]), D.num(f[tg]))[0])
    rec = M[(M.setting == setting) & (M['pos'] == pos) & (M.variable == v)
            & (M.target == tg[2:])].abs_rho.iloc[0]
    chk('G1.%s.%s' % (pos, setting[:3]),
        abs(a - rec) < 1e-9 and abs(a - b) > 1e-9,
        'the recorded statistic equals the DEVELOPMENT value (%.6f) and differs from the '
        'all-rows value (%.6f) -- the restriction binds' % (a, b))
    del f, dev
W('')

W('=' * 112)
W('%d checks, %d passed, %d failed' % (NP_ + NF, NP_, NF))
W('=' * 112)
io.open(os.path.join(SEL, 'SELECTION_VALIDATION.txt'), 'w',
        encoding='utf-8').write('\n'.join(OUT) + '\n')
print('')
print('wrote selection/SELECTION_VALIDATION.txt')
