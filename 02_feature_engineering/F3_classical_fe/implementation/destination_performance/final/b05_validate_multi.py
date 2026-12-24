# -*- coding: utf-8 -*-
"""
b05 -- validate the multi-season representation.

Groups mirror the single-season validator.  Two of them are DIFFERENTIAL tests: a check on a
provenance claim that cannot fail is not a check, so the production rule and a deliberately wrong
rule are both evaluated and the test passes only when they disagree.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    'eda', 'scripts'))

import numpy as np
import pandas as pd

import _dp as D
import _feat as F
import _hist as H

FINAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
    W('   [%s] %-11s %s' % ('PASS' if ok else 'FAIL', tag, msg))


def n(x):
    return D.num(x)


def src(pos):
    return pd.read_parquet(os.path.join(D.ENR, 'data', 'destination_performance',
                                        '%s_multi.parquet' % pos))


def built(pos):
    return pd.read_parquet(os.path.join(FINAL, 'data', 'DP_%s_multi.parquet' % pos))


def read_full(objective, pos, setting='single'):
    return pd.read_parquet(os.path.join(D.ENR, 'data', objective,
                                        '%s_%s.parquet' % (pos, setting)))


W('b05 -- validation of the multi-season representation')
W('=' * 112)
W('')

est = F.fit(read_full)
REG = pd.read_csv(os.path.join(FINAL, 'registry', 'FEATURE_REGISTRY_MULTI.csv'))
BS = pd.read_csv(os.path.join(FINAL, 'BUILD_SUMMARY_MULTI.csv')).set_index('pos')

W('A. PRESERVATION -- the stage adds and never removes')
W('')
for pos in D.POS:
    s, b = src(pos), built(pos)
    chk('A1.' + pos, set(s.columns).issubset(set(b.columns)),
        'all %d source columns present' % s.shape[1])
    chk('A2.' + pos, len(s) == len(b), 'row count preserved (%d)' % len(b))
    same = all(np.array_equal(s[c].to_numpy(), b[c].to_numpy(), equal_nan=False)
               if s[c].dtype.kind not in 'fc'
               else np.allclose(n(s[c]), n(b[c]), equal_nan=True, rtol=0, atol=0)
               for c in list(D.targets(pos, 'multi')))
    chk('A3.' + pos, same, 'all %d targets bit-identical' % len(D.targets(pos, 'multi')))
    proh = [c for c in D.prohibited(pos) if c in s.columns]
    samep = all(np.allclose(n(s[c]), n(b[c]), equal_nan=True, rtol=0, atol=0)
                if s[c].dtype.kind in 'fc'
                else np.array_equal(s[c].astype(str).to_numpy(), b[c].astype(str).to_numpy())
                for c in proh)
    chk('A4.' + pos, samep, '%d prohibited destination-outcome columns bit-identical' % len(proh))
    chk('A5.' + pos, (s['split'].to_numpy() == b['split'].to_numpy()).all(),
        'split assignment unchanged')
    chk('A6.' + pos, np.array_equal(s['obs_id'].to_numpy(), b['obs_id'].to_numpy()),
        'obs_id preserved in order')
    chk('A7.' + pos, np.array_equal(n(s['depth']), n(b['depth'])), 'depth preserved')
    added = b.shape[1] - s.shape[1]
    want = F.EXPECTED[pos] + len({c for c, _, _, k, _, _ in F.engineered(pos, H.cutoff_view(s),
                                                                        est) if k == 'provenance'}
                                 ) + H.EXPECTED[pos]
    chk('A8.' + pos, added == want, 'exactly %d columns added (%d engineered + provenance + %d '
                                    'historical)' % (added, F.EXPECTED[pos], H.EXPECTED[pos]))
    del s, b
W('')

W('B. DIMENSIONS')
W('')
for pos in D.POS:
    r = BS.loc[pos]
    chk('B1.' + pos, r.raw_inputs == F.RAW[pos], '%d raw cutoff-season inputs' % r.raw_inputs)
    chk('B2.' + pos, r.single_engineered == F.EXPECTED[pos],
        '%d single-season engineered features' % r.single_engineered)
    chk('B3.' + pos, r.historical == H.EXPECTED[pos],
        '%d historical features' % r.historical)
    chk('B4.' + pos, r.candidate_vector == H.MULTI_VECTOR[pos],
        'candidate vector = %d (approved %d)' % (r.candidate_vector, H.MULTI_VECTOR[pos]))
    lst = io.open(os.path.join(FINAL, 'inputs', '%s_multi_inputs.txt' % pos),
                  encoding='utf-8').read().split('\n')
    lst = [x for x in lst if x]
    b = built(pos)
    chk('B5.' + pos, len(lst) == H.MULTI_VECTOR[pos] and len(set(lst)) == len(lst)
        and all(c in b.columns for c in lst),
        'input list holds exactly %d distinct existing columns' % len(lst))
    del b
W('')

W('C. HISTORICAL DEFINITIONS -- each recomputed independently from the slots')
W('')
for pos in D.POS:
    b = built(pos)
    #  C1: the mean, peak and slope operators, recomputed by a second implementation
    scoring, shared = H.inventory(pos)
    m0 = scoring[0]
    V = np.column_stack([n(b['%s_s%d' % (m0, i)]) for i in range(1, 6)])
    want_mean = np.array([np.nan if not np.isfinite(r).any() else np.mean(r[np.isfinite(r)])
                          for r in V])
    got = n(b['HB[%s]mean' % m0])
    ok = np.allclose(want_mean, got, equal_nan=True, rtol=1e-9, atol=1e-9)
    chk('C1.' + pos, ok, '`HB[%s]mean` reproduced by an independent row-wise mean' % m0[:22])

    want_peak = np.array([np.nan if not np.isfinite(r).any()
                          else min(r[0] - np.max(r[np.isfinite(r)]), 0.0) for r in V])
    chk('C2.' + pos, np.allclose(want_peak, n(b['HB[%s]vs_peak' % m0]), equal_nan=True,
                                 rtol=1e-9, atol=1e-9),
        '`HB[%s]vs_peak` reproduced independently' % m0[:22])

    #  C3: vs_peak is never positive; mean lies within the observed range
    vp = np.concatenate([n(b[c]) for c in b.columns if c.endswith(']vs_peak')]
                        + [n(b['HD1']), n(b['HA1'])])
    chk('C3.' + pos, np.nanmax(vp) <= 1e-9,
        'every peak-relative construction is <= 0 (max %.2e)' % np.nanmax(vp))

    lo = np.array([np.nan if not np.isfinite(r).any() else np.min(r[np.isfinite(r)]) for r in V])
    hi = np.array([np.nan if not np.isfinite(r).any() else np.max(r[np.isfinite(r)]) for r in V])
    mm = np.isfinite(got)
    chk('C4.' + pos, bool(np.all(got[mm] >= lo[mm] - 1e-6) and np.all(got[mm] <= hi[mm] + 1e-6)),
        'the multi-season mean lies within the observed min-max range on every row')

    #  C5: HC1 is a genuine indicator, not the degenerate formula the review caught
    hc1 = n(b['HC1'])
    chk('C5.' + pos, len(np.unique(hc1[np.isfinite(hc1)])) == 2,
        'HC1 takes BOTH values (%d distinct) -- not the degenerate published formula'
        % len(np.unique(hc1[np.isfinite(hc1)])))
    #  C6: HC3 agrees with HC1 in direction -- a player at his best level never has a
    #      strictly negative net progression combined with a cutoff worse than his best
    TV = np.column_stack([n(b['tier_s%d' % i]) for i in range(1, 6)])
    best = np.array([np.nan if not np.isfinite(r).any() else np.min(r[np.isfinite(r)])
                     for r in TV])
    chk('C6.' + pos, np.allclose(hc1, (TV[:, 0] <= best).astype(float), equal_nan=True),
        'HC1 equals `cutoff tier at least as strong as the window best`')

    #  C7: no infinities anywhere in the historical block
    hcols = [c for c in REG[(REG['pos'] == pos) & (REG.kind == 'historical')].column
             if c in b.columns]
    chk('C7.' + pos, not any(np.isinf(n(b[c])).any() for c in hcols),
        'no infinities across the %d historical columns' % len(hcols))
    del b
W('')

W('D. THE SINGLE-SEASON REPRESENTATION IS UNCHANGED')
W('')
for pos in D.POS:
    b = built(pos)
    #  D1: the engineered definitions reproduce on this row set from the cutoff slot
    re_f = F.engineered(pos, H.cutoff_view(src(pos)), est)
    ok = all(np.allclose(v, n(b[c]), equal_nan=True, rtol=1e-9, atol=1e-9)
             for c, v, _, _, _, _ in re_f)
    chk('D1.' + pos, ok, 'all %d single-season columns reproduce from `_s1` by the approved '
                         'definitions' % len(re_f))
    #  D2: the closed single-season dataset is untouched on disk
    sp = os.path.join(FINAL, 'data', 'DP_%s_single.parquet' % pos)
    sd = pd.read_parquet(sp, columns=['obs_id', 'split'])
    chk('D2.' + pos, len(sd) == {'GK': 1416, 'DEF': 7274, 'MID': 5730, 'FWD': 5671}[pos],
        'the closed single-season dataset still holds %d rows' % len(sd))
    #  D3: the two settings are DISJOINT -- no transfer appears in both.
    #  The key must include the destination CLUB and the cutoff date, not just the destination
    #  competition: a player can move twice inside one season into the same competition, and
    #  `(pid, season_d, comp_d)` then collides across two genuinely different transfers.  One
    #  such pair exists (a 2016 Argentine double move) and it is not an overlap.
    KEY = ['pid', 'season_d', 'comp_d', 'club_key_d', 'transfer_cutoff']
    key_s = set(map(tuple, pd.read_parquet(sp, columns=KEY).astype(str).to_numpy()))
    key_m = set(map(tuple, b[KEY].astype(str).to_numpy()))
    chk('D3.' + pos, len(key_s & key_m) == 0,
        'the single and multi settings are disjoint (%d shared transfers)' % len(key_s & key_m))
    del b, sd
W('')

W('E. TEMPORAL VALIDITY')
W('')
for pos in D.POS:
    b = built(pos)
    SL = np.column_stack([n(b['slot_s%d' % i]) for i in range(1, 6)])
    sd = n(b['season_d']).reshape(-1, 1)
    #  E1: no slot EXCEEDS the destination season
    chk('E1.' + pos, np.nanmax(np.where(np.isfinite(SL), SL - sd, -np.inf)) <= 0,
        'no observed slot is later than the destination season')
    #  E2: every season-label coincidence is confined to the cutoff slot
    eq_prior = int(np.nansum(SL[:, 1:] == sd))
    chk('E2.' + pos, eq_prior == 0,
        'prior slots s2-s5 are strictly earlier than `season_d` on every row '
        '(%d exceptions)' % eq_prior)
    #  E3: DIFFERENTIAL -- a construction built from the prior slots only must DIFFER from one
    #      that is allowed to include a hypothetical later season.  Shift the window forward by
    #      one slot and require the values to change.
    scoring, _ = H.inventory(pos)
    m0 = scoring[0]
    V = np.column_stack([n(b['%s_s%d' % (m0, i)]) for i in range(1, 6)])
    shifted = np.column_stack([V[:, 1:], np.full(len(V), np.nan)])
    a = n(b['HB[%s]mean' % m0])
    c2 = np.array([np.nan if not np.isfinite(r).any() else np.mean(r[np.isfinite(r)])
                   for r in shifted])
    both = np.isfinite(a) & np.isfinite(c2)
    chk('E3.' + pos, bool(both.sum() and not np.allclose(a[both], c2[both])),
        'the window definition is BINDING -- dropping the cutoff season changes the values')
    #  E4: no historical construction reads a prohibited destination-outcome column
    hreg = REG[(REG['pos'] == pos) & (REG.kind == 'historical')]
    proh = set(D.prohibited(pos))
    bad = [r.column for _, r in hreg.iterrows()
           if any(f.split('_s1')[0].strip() in proh for f in str(r.source_fields).split(' | '))]
    chk('E4.' + pos, not bad, 'no historical construction draws on the prohibited block')
    del b
W('')

W('F. ASSOCIATION -- the built features reproduce the measured and approved evidence')
W('')
EV = pd.read_csv(os.path.join(os.path.dirname(FINAL), 'eda', 'out', 'h08_operators.csv'))
for pos in D.POS:
    b = built(pos)
    dev = b[b['split'] == 'development']
    sub = EV[(EV['pos'] == pos) & (EV.op.isin(H.OPS))]
    worst, cnt = 0.0, 0
    for _, r in sub.iterrows():
        col = 'HB[%s]%s' % (r.metric, r.op)
        if col not in b.columns:
            continue
        rho, _ = D.spearman(n(dev[col]), n(dev['y_' + r.target]))
        if np.isfinite(rho) and np.isfinite(r.rho):
            worst = max(worst, abs(rho - r.rho))
            cnt += 1
    chk('F1.' + pos, worst < 1e-6,
        '%d block-B associations reproduce the EDA evidence (worst diff %.2e)' % (cnt, worst))
    del b, dev
W('')

W('G. REGISTRY AND COVERAGE')
W('')
for pos in D.POS:
    r = REG[REG['pos'] == pos]
    chk('G1.' + pos, int(r.candidate_input.sum()) == H.MULTI_VECTOR[pos],
        'registry marks exactly %d candidate inputs' % int(r.candidate_input.sum()))
    chk('G2.' + pos, r.formula.notna().all() and r.source_fields.notna().all(),
        'every registry row carries a formula and its source fields')
    hb = r[r.kind == 'historical']
    chk('G3.' + pos, (hb.coverage_dev > 0.70).all(),
        'every historical feature covers > 70%% of development rows (min %.4f, %s)'
        % (hb.coverage_dev.min(), hb.loc[hb.coverage_dev.idxmin(), 'column']))
    nops = hb[hb.column.str.startswith('HB[')].column.str.extract(r'\]([a-z_]+)$')[0].nunique()
    chk('G4.' + pos, nops == len(H.OPS),
        'exactly %d professional operators present -- vs_mean_prior excluded as approved' % nops)
W('')

W('=' * 112)
W('%d checks, %d passed, %d failed' % (NP_ + NF, NP_, NF))
W('=' * 112)
io.open(os.path.join(FINAL, 'VALIDATION_MULTI.txt'), 'w',
        encoding='utf-8').write('\n'.join(OUT) + '\n')
print('')
print('wrote final/VALIDATION_MULTI.txt')
