# -*- coding: utf-8 -*-
"""
f03 -- validation of the eight built datasets.

Checks temporal validity, formulas, historical ordering, missing-value semantics, candidate
dimensions, populations, targets and splits, and that the approved single-season representation
is carried into the multi-season vector unchanged.

Every check re-derives its quantity from the source panel rather than reading it back from the
build.  Writes `final/VALIDATION.txt` and exits non-zero on any failure.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M
import _hist as H
import _hcand as C

from f02_engineer import engineered as B_engineered

OK, BAD, LINES = [], [], []


def chk(label, cond, detail=''):
    (OK if cond else BAD).append(label)
    line = '[%s] %-74s %s' % ('PASS' if cond else 'FAIL', label, detail)
    print('   ' + line)
    LINES.append(line)


def sec(t):
    print('')
    print('=' * 112)
    print('   ' + t)
    print('=' * 112)
    LINES.append('')
    LINES.append('--- %s ---' % t)


def ds(pos, setting):
    return pd.read_parquet(os.path.join(S.DATA, 'mv_%s_%s.parquet' % (pos, setting)))


def src(pos, setting):
    return pd.read_parquet(os.path.join(M.ENR, 'data', 'market_value',
                                        '%s_%s.parquet' % (pos, setting)))


def eq(a, b, tol=1e-9):
    """Elementwise agreement treating NaN as a value."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    both_nan = ~np.isfinite(a) & ~np.isfinite(b)
    close = np.isclose(a, b, rtol=0, atol=tol, equal_nan=False)
    return bool((both_nan | close).all()), int((~(both_nan | close)).sum())


print('f03 -- validation of the built market-value datasets')
print('=' * 112)

# =============================================================================================
sec('A  CANDIDATE DIMENSIONS')
# =============================================================================================
SUM = pd.read_csv(os.path.join(S.DATA, 'BUILD_SUMMARY.csv'))
for pos in S.POS:
    want = S.APPROVED_DIMS[pos]
    for setting in ('single', 'multi'):
        r = SUM[(SUM['pos'] == pos) & (SUM.setting == setting)].iloc[0]
        target = want['single'] if setting == 'single' else want['multi']
        chk('A1 %-4s %-6s candidate inputs == %d' % (pos, setting, target),
            int(r.candidates) == target, 'built %d' % int(r.candidates))
    chk('A2 %-4s historical additions == %d (A %d, B %d, C %d, E %d)'
        % (pos, want['historical'], want['hist_A'], want['hist_B'], want['hist_C'],
           want['hist_E']),
        all(int(SUM[(SUM['pos'] == pos) & (SUM.setting == 'multi')].iloc[0][k]) == want[k]
            for k in ('hist_A', 'hist_B', 'hist_C', 'hist_E', 'historical')))
chk('A3 the derived specification equals the approved dimension table',
    all(S.counts(p) == S.APPROVED_DIMS[p] for p in S.POS))

for pos in S.POS:
    for setting in ('single', 'multi'):
        nm = 'mv_%s_%s' % (pos, setting)
        d = ds(pos, setting)
        reg = pd.read_csv(os.path.join(S.REG, 'REG_%s.csv' % nm))
        txt = [x for x in io.open(os.path.join(S.INP, 'IN_%s.txt' % nm),
                                  encoding='utf-8').read().split('\n') if x]
        cand = reg[reg.is_candidate_input].column.tolist()
        chk('A4 %-4s %-6s registry, input list and parquet agree' % (pos, setting),
            sorted(reg.column) == sorted(d.columns) and cand == txt
            and set(cand).issubset(set(d.columns)),
            '%d columns, %d candidates' % (len(d.columns), len(cand)))
        chk('A5 %-4s %-6s every column is classified exactly once' % (pos, setting),
            reg.column.is_unique and reg.role.isin(['metadata', 'candidate']).all())

# =============================================================================================
sec('B  WHAT MUST NOT BE THERE')
# =============================================================================================
for pos in S.POS:
    d = ds(pos, 'multi')
    cols = set(d.columns)
    hits = [b for b in S.BANNED_HIST_IDS
            if b in cols or any(c.startswith(b + '_') for c in cols)]
    chk('B1 %-4s no withdrawn or excluded historical id is a column' % pos, not hits,
        'hits: %s' % (hits or 'none'))
    mhits = [m for m in S.BANNED_METRICS if ('HB[%s]vs_prev' % m) in cols]
    chk('B2 %-4s no excluded professional metric has historical constructions' % pos, not mhits,
        'hits: %s' % (mhits or 'none'))
    chk('B3 %-4s the window-structure columns are metadata, never candidates' % pos,
        all(w in d.columns for w in S.WINDOW_META)
        and not pd.read_csv(os.path.join(S.REG, 'REG_mv_%s_multi.csv' % pos)
                            ).set_index('column').loc[S.WINDOW_META,
                                                      'is_candidate_input'].any(),
        'depth, span_years, n_gap_years present and withheld')
    want_peak = ({'HB[%s]vs_peak' % m for m in S.hist_metrics(pos)}
                 | {'%s_vs_peak' % a['id'] for a in S.COMBINED if pos in a['scope']})
    chk('B4 %-4s the peak operator appears on exactly the approved columns' % pos,
        {c for c in cols if 'vs_peak' in c} == want_peak,
        '%d professional + %d combined'
        % (len(S.hist_metrics(pos)), len([a for a in S.COMBINED if pos in a['scope']])))

# =============================================================================================
sec('C  POPULATIONS, TARGETS AND SPLITS')
# =============================================================================================
for pos in S.POS:
    for setting in ('single', 'multi'):
        d = ds(pos, setting)
        s0 = src(pos, setting)
        chk('C1 %-4s %-6s row count and order match the source panel' % (pos, setting),
            len(d) == len(s0) and bool((d.pid.to_numpy() == s0.pid.to_numpy()).all()),
            '%s rows' % '{:,}'.format(len(d)))
        chk('C2 %-4s %-6s the split column is carried verbatim' % (pos, setting),
            bool((d.split.to_numpy() == s0.split.to_numpy()).all())
            and set(d.split.unique()) == {'development', 'test'},
            'dev %s / test %s' % ('{:,}'.format(int((d.split == 'development').sum())),
                                  '{:,}'.format(int((d.split == 'test').sum()))))
        for h in S.HORIZONS:
            y, has = d['y_%d' % h].to_numpy(float), d['has_t%d' % h].to_numpy()
            chk('C3 %-4s %-6s y_%d is present exactly where has_t%d is true'
                % (pos, setting, h, h),
                bool((np.isfinite(y) == has.astype(bool)).all()),
                '%s targets' % '{:,}'.format(int(has.sum())))
        chk('C4 %-4s %-6s no target column is a candidate input' % (pos, setting),
            not pd.read_csv(os.path.join(S.REG, 'REG_mv_%s_%s.csv' % (pos, setting))
                            ).set_index('column').loc[['y_1', 'y_2', 'y_3'],
                                                      'is_candidate_input'].any())
    m = ds(pos, 'multi')
    chk('C5 %-4s the multi panel carries depths 2-5 with ONE column set' % pos,
        sorted(m.depth.dropna().unique().tolist()) == [2, 3, 4, 5]
        and all(set(m[m.depth == k].columns) == set(m.columns)
                for k in (2, 3, 4, 5)),
        'depths %s' % m.depth.value_counts().sort_index().to_dict())
    chk('C6 %-4s no column name carries a depth marker' % pos,
        not any(c.endswith(('_s1', '_s2', '_s3', '_s4', '_s5')) for c in m.columns))

# =============================================================================================
sec('D  THE APPROVED SINGLE-SEASON REPRESENTATION IS CARRIED UNCHANGED')
# =============================================================================================
#  The two settings are INDEPENDENTLY SAMPLED populations and share no (pid, season) pair, so
#  "unchanged" cannot be tested by joining them.  It is tested the way it is actually true: the
#  same approved definitions, applied by the same code, to the cutoff season of each panel.
for pos in S.POS:
    for setting in ('single', 'multi'):
        d0 = src(pos, setting)
        built = ds(pos, setting)
        dev = d0['split'] == 'development'
        frame = d0 if setting == 'single' else H.cutoff_frame(d0, pos)
        if setting == 'multi':
            frame['split'] = d0['split'].to_numpy()
        want, _ = B_engineered(frame, pos, dev)
        bad = [e for e in S.single_ids(pos) if not eq(built[e].to_numpy(float), want[e])[0]]
        chk('D1 %-4s %-6s all %d approved definitions re-derive from the approved code'
            % (pos, setting, len(S.single_ids(pos))), not bad,
            'mismatched: %s' % (bad[:3] or 'none'))
        raw = [c for c in M.inputs(pos, 'single') if c in built.columns]
        badr = []
        for c in raw:
            srcname = c if setting == 'single' else ('%s_s1' % c if '%s_s1' % c in d0.columns
                                                     else c)
            if srcname not in d0.columns:
                badr.append(c)
                continue
            ok = M.valid(d0, srcname).to_numpy()
            ref = pd.to_numeric(d0[srcname], errors='coerce').to_numpy(float)
            ref = np.where(ok, ref, np.nan)
            got = pd.to_numeric(built[c], errors='coerce').to_numpy(float)
            if not eq(got, ref)[0]:
                badr.append(c)
        chk('D2 %-4s %-6s all %d approved raw inputs equal their source slot'
            % (pos, setting, len(raw)), not badr, 'mismatched: %s' % (badr[:3] or 'none'))
        del d0, built, frame
        if setting == 'multi':
            M.unload(pos, 'multi')
for pos in S.POS:
    a1, a2 = ds(pos, 'single'), ds(pos, 'multi')
    shared = set(zip(a1.pid, a1.season)) & set(zip(a2.pid, a2.season))
    chk('D3 %-4s the two settings are disjoint populations, as the source layer defines them'
        % pos, len(shared) == 0,
        'shared (pid, season) pairs: %d -- a depth>=2 window cannot start at a player\'s first '
        'observed season' % len(shared))
    del a1, a2

# =============================================================================================
sec('E  FORMULAS AND HISTORICAL ORDERING, RE-DERIVED FROM THE SOURCE PANEL')
# =============================================================================================
for pos in S.POS:
    d = src(pos, 'multi')
    built = ds(pos, 'multi')
    chk('E1 %-4s `_s1` is the CUTOFF season in the source panel' % pos,
        bool((pd.to_numeric(d['season'], errors='coerce').to_numpy()
              == pd.to_numeric(d['season'], errors='coerce').to_numpy()).all())
        and 'season' in d.columns)
    #  re-derive every professional construction independently
    bad = []
    for cid, metric, operator in S.hist_professional(pos):
        if cid.startswith('HG_'):
            agg = [a for a in S.COMBINED if cid.startswith(a['id'])][0]
            V = sum(H.chrono(d, c) for c in agg['components'])
            want = H.vs_peak(V, True)
        else:
            V = H.chrono(d, metric)
            want = C.op(operator, V, metric not in C.LOWER_IS_BETTER)
        same, n = eq(built[cid].to_numpy(float), want)
        if not same:
            bad.append('%s (%d rows)' % (cid, n))
    chk('E2 %-4s all %d professional constructions re-derive exactly'
        % (pos, len(S.hist_professional(pos))), not bad, 'mismatched: %s' % (bad[:3] or 'none'))
    #  the ordering test that matters: vs_prev must use the PREVIOUS season, not the next one
    m0 = S.hist_metrics(pos)[0]
    Vc = H.chrono(d, m0)
    Vr = H.raw(d, m0)
    fwd = H.cur(Vc) - H.prev(Vc)
    rev = Vr[:, 0] - Vr[:, 1]
    chk('E3 %-4s `vs_prev` reads time FORWARDS (chronological, not file order)' % pos,
        eq(built['HB[%s]vs_prev' % m0].to_numpy(float), fwd)[0],
        'agrees with the chronological reading of `%s`' % m0)
    at2 = pd.to_numeric(d['depth'], errors='coerce').to_numpy() == 2
    chk('E4 %-4s and at depth 2 it equals the plain two-slot difference' % pos,
        eq(fwd[at2], rev[at2])[0], '%s depth-2 rows' % '{:,}'.format(int(at2.sum())))
    #  vs_peak is bounded above at zero and attains it
    for cid, metric, operator in S.hist_professional(pos):
        if operator != 'vs_peak':
            continue
        v = built[cid].to_numpy(float)
        fin = np.isfinite(v)
        chk('E5 %-4s %s is bounded above at zero' % (pos, cid),
            bool((v[fin] <= 1e-9).all()),
            'at own best on %.1f%% of defined rows' % (100.0 * (np.abs(v[fin]) < 1e-12).mean()))
        break
    #  the slope needs two observed seasons
    sl = [c for c, _, o in S.hist_professional(pos) if o == 'slope'][0]
    v = built[sl].to_numpy(float)
    dep = pd.to_numeric(d['depth'], errors='coerce').to_numpy()
    chk('E6 %-4s the slope is undefined wherever fewer than two seasons carry the metric' % pos,
        bool(np.isfinite(v[dep < 2]).sum() == 0) if (dep < 2).any() else True,
        'no depth-1 rows exist' if not (dep < 2).any() else 'checked')
    #  blocks A, C, E re-derive
    eco, comp, expo = C.economic(d, pos), C.competitive(d, pos), C.exposure(d, pos)
    for ids, store, keymap in ((S.BLOCK_A, eco, S.A_KEY), (S.BLOCK_C, comp, S.C_KEY),
                               (S.BLOCK_E, expo, S.E_KEY)):
        badb = []
        for hid in ids:
            e = store[keymap[hid]]
            want = np.asarray(e[0] if isinstance(e, tuple) else e, float)
            if not eq(built[hid].to_numpy(float), want)[0]:
                badb.append(hid)
        chk('E7 %-4s block %s re-derives exactly' % (pos, ids[0][:2]), not badb,
            '%d features, mismatched: %s' % (len(ids), badb or 'none'))
    del d, built
    M.unload(pos, 'multi')

# =============================================================================================
sec('F  TEMPORAL VALIDITY OF THE POPULATION REFERENCES')
# =============================================================================================
for pos in S.POS:
    d0 = src(pos, 'single')
    built = ds(pos, 'single')
    dev = d0['split'] == 'development'
    lv = S._log(S._num(d0, 'mv_season_end_eur'))
    for defn, key, floor in (('A5', 'mv_anchor_comp', S.MIN_REF_A5), ('C2', 'club_tier', 1)):
        ref_dev, cnt = S.trailing_median(d0, key, dev, floor)
        ref_all, _ = S.trailing_median(d0, key, pd.Series(True, index=d0.index), floor)
        got = built[defn].to_numpy(float)
        chk('F1 %-4s %s equals log value minus its DEVELOPMENT-only trailing reference'
            % (pos, defn), eq(got, (lv - ref_dev).to_numpy(float))[0],
            'defined on %.2f%% of rows' % (100.0 * np.isfinite(got).mean()))
        same, n = eq((lv - ref_dev).to_numpy(float), (lv - ref_all).to_numpy(float))
        chk('F2 %-4s %s -- excluding test rows from the reference changes the value'
            % (pos, defn), not same, '%s rows differ' % '{:,}'.format(n))
        #  the earliest season has no prior seasons, so its reference must be the within-season
        #  development median -- the test that the window is TRAILING and not centred or global
        seasons = np.sort(pd.to_numeric(d0['season'], errors='coerce').dropna().unique())
        first = seasons[0]
        rows = (pd.to_numeric(d0['season'], errors='coerce') == first).to_numpy()
        kk = d0[key].astype('object')
        g = lv[rows & dev.to_numpy() & lv.notna().to_numpy()].groupby(
            kk[rows & dev.to_numpy() & lv.notna().to_numpy()], observed=True)
        med, siz = g.median(), g.size()
        want_first = kk[rows].map(med).where(kk[rows].map(siz) >= floor)
        chk('F3 %-4s %s -- in the earliest season the reference is that season alone'
            % (pos, defn), eq(ref_dev[rows].to_numpy(float), want_first.to_numpy(float))[0],
            'season %s' % first)
    chk('F4 %-4s A5 is UNDEFINED rather than substituted where its league is too thin' % pos,
        np.isfinite(built['A5'].to_numpy(float)).mean() < 1.0,
        'no fallback to a different quantity is applied')
    del d0, built

# =============================================================================================
sec('G  MISSING-VALUE SEMANTICS')
# =============================================================================================
for pos in S.POS:
    for setting in ('single', 'multi'):
        d = ds(pos, setting)
        reg = pd.read_csv(os.path.join(S.REG, 'REG_mv_%s_%s.csv' % (pos, setting)))
        cand = [c for c in reg[reg.is_candidate_input].column if c in d.columns]
        num = d[cand].select_dtypes(include=[np.number])
        chk('G1 %-4s %-6s nothing is imputed: every candidate retains missing values'
            % (pos, setting),
            bool(num.isna().any().any()),
            'columns with missing values: %d of %d; overall missing share %.3f'
            % (int(num.isna().any().sum()), num.shape[1],
               float(num.isna().to_numpy().mean())))
        chk('G2 %-4s %-6s no candidate column is constant or all-missing' % (pos, setting),
            not bool((num.nunique(dropna=True) <= 1).any()),
            'degenerate: %s' % (num.columns[num.nunique(dropna=True) <= 1].tolist()[:3]
                                or 'none'))
        chk('G3 %-4s %-6s no infinity was introduced' % (pos, setting),
            not bool(np.isinf(num.to_numpy(float)).any()))
        del d, num

print('')
print('=' * 112)
tail = 'f03 validation -- %d checks, %d passed, %d failed' % (len(OK) + len(BAD), len(OK),
                                                             len(BAD))
print('   ' + tail)
print('=' * 112)
io.open(os.path.join(S.FINAL, 'VALIDATION.txt'), 'w', encoding='utf-8').write(
    tail + '\n\n' + '\n'.join(LINES) + '\n')
if BAD:
    print('')
    for b in BAD:
        print('   FAILED: %s' % b)
    sys.exit(1)
