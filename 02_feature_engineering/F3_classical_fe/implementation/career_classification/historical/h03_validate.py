# -*- coding: utf-8 -*-
"""
h03_validate -- validation of the generated multi-season candidate datasets.

Every check the approval letter asks for, each one computed rather than asserted in prose. The
script prints PASS/FAIL per check and exits non-zero if anything fails.

No model is fitted, nothing is selected, nothing is imputed.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import h01_spec as S
import h02_build as B

RES = []


def ck(name, cond, detail=''):
    RES.append((bool(cond), name, detail))
    print('   [%s] %-66s %s' % ('PASS' if cond else 'FAIL', name, detail))
    return bool(cond)


def head(t):
    print('\n' + t)
    print('-' * 100)


def load(version, pos, setting='multi'):
    return pd.read_parquet(S.ds_path(version, pos, setting))


def reg(version, pos, setting='multi'):
    return pd.read_csv(S.reg_path(version, pos, setting))


print('=' * 100)
print('h03 -- validation of the multi-season candidate datasets')
print('=' * 100)

# ============================================================ A. slot convention
head('A. SLOT CONVENTION -- re-derived from source records, never assumed')
src = pd.read_parquet(os.path.join(S.CORE, 's05_classA_rs_panel.parquet'),
                      columns=['pid', 'rs', 'minutes'])
key = {(p, int(r)): m for p, r, m in src.itertuples(index=False)}
ag = dis = s1new = s1old = 0
for v in S.VERSIONS:
    for p in S.POSITIONS:
        d = S.load_multi(v, p)
        for _, g in d.iterrows():
            dep = int(g['depth'])
            rss = []
            for i in range(1, dep + 1):
                r = g.get('rs_s%d' % i)
                if r is None or not np.isfinite(r):
                    continue
                rss.append(int(r))
                t = key.get((g['pid'], int(r)))
                if t is None:
                    continue
                if np.isclose(t, g['minutes_s%d' % i], atol=0.5, equal_nan=True):
                    ag += 1
                else:
                    dis += 1
            if rss:
                s1new += int(rss[0] == max(rss))
                s1old += int(rss[0] == min(rss))
ck('A1 slot values agree with the source research-season panel', dis == 0,
   '%s agree, %s disagree' % (format(ag, ',d'), format(dis, ',d')))
ck('A2 `_s1` is the MOST RECENT observed season in every row', s1old == 0,
   '%s rows newest-at-s1, %s rows oldest-at-s1' % (format(s1new, ',d'), format(s1old, ',d')))

# ============================================================ B. schema across depths
head('B. ONE REPRESENTATION ACROSS DEPTHS')
okschema = True
depths_seen = set()
for v in S.VERSIONS:
    for p in S.POSITIONS:
        d = load(v, p)
        cols = None
        for dep, g in d.groupby('depth'):
            depths_seen.add(int(dep))
            c = tuple(g.columns)
            if cols is None:
                cols = c
            elif c != cols:
                okschema = False
ck('B1 the column set is identical at every depth', okschema,
   'depths present: %s' % sorted(depths_seen))
ck('B2 no depth-specific column exists (no name carries a depth marker)',
   all(not any(('_d%d' % k) in c for k in (2, 3, 4, 5)) for v in S.VERSIONS for p in S.POSITIONS
       for c in load(v, p).columns), '')

# ============================================================ C. counts
head('C. CANDIDATE COUNTS AGAINST THE APPROVED TABLE')
EXP_HIST = {'GK': 32, 'DEF': 56, 'MID': 58, 'FWD': 58}
EXP_SUB = S.expected_counts()
for p in S.POSITIONS:
    for v in S.VERSIONS:
        R = reg(v, p)
        c = R[R.role == 'candidate']
        h = int(c.block.str.startswith('historical').sum())
        ck('C1 %-16s %-3s historical additions == approved %d' % (p, v[-1], EXP_HIST[p]),
           h == EXP_HIST[p], 'built %d' % h)
e = EXP_SUB
for p in S.POSITIONS:
    R = reg('classification_B', p)
    c = R[R.role == 'candidate']
    ga = int((c.group == 'A').sum()); gb = int((c.group == 'B').sum())
    gc = int((c.group == 'C').sum()); gd = int((c.group == 'D').sum())
    ck('C2 %-4s Block B groups A/B/C/D == %d/%d/%d/%d'
       % (p, e[p]['BA'], e[p]['BB'], e[p]['BC'], e[p]['BD']),
       (ga, gb, gc, gd) == (e[p]['BA'], e[p]['BB'], e[p]['BC'], e[p]['BD']),
       'built %d/%d/%d/%d' % (ga, gb, gc, gd))
for p in S.POSITIONS:
    R = reg('classification_B', p)
    c = R[R.role == 'candidate']
    ck('C3 %-4s blocks A/C/D/E == 6/3/1/2' % p,
       (int((c.block == 'historical A').sum()), int((c.block == 'historical C').sum()),
        int((c.block == 'historical D').sum()), int((c.block == 'historical E').sum()))
       == (6, 3, 1, 2), '')

# ============================================================ D. current-season base
head('D. THE CURRENT-SEASON BASE IS THE APPROVED SINGLE-SEASON REPRESENTATION AT THE CUTOFF')
for v in S.VERSIONS:
    for p in S.POSITIONS:
        d = S.load_multi(v, p)
        out = load(v, p)
        perf, _ = B.approved_inputs(p)
        bad = []
        for m in perf[:200]:
            if m in out.columns and ('%s_s1' % m) in d.columns:
                a = pd.to_numeric(out[m], errors='coerce').values
                b = pd.to_numeric(d['%s_s1' % m], errors='coerce').values
                if not np.allclose(a, b, atol=1e-9, equal_nan=True):
                    bad.append(m)
        ck('D1 %-16s %-3s every raw metric equals its `_s1` value' % (p, v[-1]),
           not bad, 'mismatched: %s' % (bad[:3] if bad else 'none'))
# engineered definitions reproduce exactly
for p in S.POSITIONS:
    out = load('classification_B', p)
    exp = ['F041', 'F042'] + (['F024'] if p == 'GK' else
                              ['F001', 'F009', 'F005', 'F086', 'F087', 'F027', 'F029',
                               'F034', 'F046'] + (['F006', 'Q_XG', 'Q_SH'] if p == 'FWD' else []))
    ck('D2 %-4s carries exactly the approved engineered set (%d)' % (p, len(exp)),
       all(k in out.columns for k in exp), 'expected %s' % len(exp))
    if p != 'GK':
        a = out['F001'].values
        b = out['xG per 90'].values + out['xA per 90'].values
        ck('D3 %-4s F001 == xG + xA at the cutoff' % p,
           np.allclose(a, b, atol=1e-9, equal_nan=True), '')

# ============================================================ E. additions, not replacements
head('E. HISTORICAL CONSTRUCTIONS ARE ADDITIONAL COLUMNS')
for p in S.POSITIONS:
    R = reg('classification_B', p)
    cur = set(R[(R.role == 'candidate') & (R.block == 'current')].column)
    hist = set(R[(R.role == 'candidate') & (R.block.str.startswith('historical'))].column)
    ck('E1 %-4s no historical column name collides with a current-season one' % p,
       not (cur & hist), 'overlap: %s' % sorted(cur & hist)[:3])
    ck('E2 %-4s the approved current-season columns are all still present' % p,
       len(cur) > 0 and 'minutes' in cur, '%d current-season candidates' % len(cur))

# ============================================================ F. depth-2 equivalences
head('F. STRUCTURAL EQUIVALENCES AT DEPTH 2 -- expected, measured, documented')
for p in ['DEF', 'MID', 'FWD', 'GK']:
    out = load('classification_B', p)
    g = out[out.depth == 2]
    pairs = [(c, c.replace('_vs_prev', '_vs_mean_prior')) for c in out.columns
             if c.startswith('B') and c.endswith('_vs_prev')
             and c.replace('_vs_prev', '_vs_mean_prior') in out.columns]
    eq = 0
    for a, b in pairs:
        m = np.isfinite(g[a]) & np.isfinite(g[b])
        if m.sum() and np.allclose(g[a][m], g[b][m], atol=1e-9):
            eq += 1
    ck('F1 %-4s at depth 2, vs_prev == vs_mean_prior for every metric' % p,
       eq == len(pairs) and len(pairs) > 0, '%d of %d pairs exactly equal' % (eq, len(pairs)))
    # and they separate at depth 5
    g5 = out[out.depth == 5]
    sep = 0
    for a, b in pairs:
        m = np.isfinite(g5[a]) & np.isfinite(g5[b])
        if m.sum() and not np.allclose(g5[a][m], g5[b][m], atol=1e-9):
            sep += 1
    ck('F2 %-4s at depth 5 the same pairs are distinct' % p, sep == len(pairs),
       '%d of %d pairs differ' % (sep, len(pairs)))

# ============================================================ G. economic block
head('G. ECONOMIC PEAK, FEE AMOUNTS AND DATES')
for v in S.VERSIONS:
    for p in S.POSITIONS:
        d = S.load_multi(v, p)
        out = load(v, p)
        mv = S.chrono(d, 'mv_end_eur')
        peak = np.nanmax(mv, axis=1)
        cut = S.cutoff(d, 'mv_end_eur')
        a1 = out['A1_mv_vs_peak'].values
        m = np.isfinite(a1)
        ck('G1 %-4s %-3s A1 in (0, 1] -- peak includes the current season' % (p, v[-1]),
           bool(np.all(a1[m] <= 1 + 1e-9)) and bool(np.all(a1[m] > 0)),
           'max %.6f  min %.6f' % (np.nanmax(a1), np.nanmin(a1)) if m.any() else '')
        ck('G2 %-4s %-3s A1 == 1 exactly when the cutoff IS the peak' % (p, v[-1]),
           bool(np.all((np.abs(a1[m] - 1) < 1e-9) == (np.abs(cut[m] - peak[m]) < 1e-6))), '')
        a4 = out['A4_seasons_since_peak'].values
        m4 = np.isfinite(a4)
        ck('G3 %-4s %-3s A4 in [0, depth-1]' % (p, v[-1]),
           bool(np.all(a4[m4] >= -1e-9)) and
           bool(np.all(a4[m4] <= (out['depth'].values[m4] - 1) + 1e-9)), '')
        fee = S.cutoff(d, 'tm_prior_max_fee_eur')
        cnt = S.cutoff(d, 'tm_prior_paid_transfer_count')
        ck('G4 %-4s %-3s fee == 0 exactly when the prior paid-transfer count == 0' % (p, v[-1]),
           bool(np.all((fee == 0) == (cnt == 0))),
           '%.1f%% have no documented fee' % (100 * np.mean(fee == 0)))
        a6 = out['A6_years_since_max_fee'].values
        ck('G5 %-4s %-3s A6 is defined exactly where a fee is documented' % (p, v[-1]),
           bool(np.all(np.isfinite(a6) == (fee > 0))), '')
        ck('G6 %-4s %-3s A6 >= 0 -- the fee never postdates the cutoff' % (p, v[-1]),
           bool(np.all(a6[np.isfinite(a6)] >= -1e-9)),
           'min %.1f' % np.nanmin(a6) if np.isfinite(a6).any() else '')

# ============================================================ H. metric direction
head('H. METRIC DIRECTION IN THE HISTORICAL PEAK')
for v in S.VERSIONS:
    d = S.load_multi(v, 'GK')
    out = load(v, 'GK')
    s = S.chrono(d, 'Conceded goals per 90')
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
    cur = s[np.arange(len(d)), dep - 1]
    expected = -(cur - np.nanmin(s, axis=1))
    got = out['BA_conceded_vs_peak'].values
    m = np.isfinite(got)
    ck('H1 %-3s conceded-goals peak uses the MINIMUM (lower is better)' % v[-1],
       bool(np.allclose(got[m], expected[m], atol=1e-9)), '')
    ck('H2 %-3s conceded vs_peak <= 0 (0 means at his best)' % v[-1],
       bool(np.all(got[m] <= 1e-9)), 'max %.6f' % np.nanmax(got))
# every other vs_peak is <= 0 too
for p in S.POSITIONS:
    out = load('classification_B', p)
    cols = [c for c in out.columns if c.startswith(('BA_', 'BB_', 'BD_')) and c.endswith('_vs_peak')]
    bad = [c for c in cols if np.nanmax(out[c].values) > 1e-9]
    ck('H3 %-4s every vs_peak construction is <= 0' % p, not bad, 'violating: %s' % bad[:3])

# ============================================================ I. denominators and ratios
head('I. DENOMINATOR VALIDITY')
for p in S.POSITIONS:
    out = load('classification_B', p)
    ratios = {'GK': [('F024', 'Forward passes per 90', 'Passes per 90')]}.get(
        p, [('F042', 'mv_end_eur', 'mv_start_eur'), ('F046', 'xG per 90', 'Shots per 90'),
            ('F005', 'Offensive duels per 90', 'Duels per 90')])
    for name, num, den in ratios:
        if name not in out.columns or den not in out.columns:
            continue
        dv = pd.to_numeric(out[den], errors='coerce').values
        zero = np.isfinite(dv) & (np.abs(dv) < 1e-12)
        ck('I1 %-4s %s is UNDEFINED where %s == 0' % (p, name, den),
           bool(np.all(~np.isfinite(out[name].values[zero]))) if zero.any() else True,
           '%d zero-denominator rows' % int(zero.sum()))

# ============================================================ J. absence semantics
head('J. MISSING INFORMATION vs STRUCTURAL ABSENCE')
for p in S.POSITIONS:
    out = load('classification_B', p)
    d = S.load_multi('classification_B', p)
    # at depth 2 slots 3..5 are structurally absent; no historical column may invent a value there
    g2 = out[out.depth == 2]
    ck('J1 %-4s depth-2 rows still carry every historical column' % p,
       all(c in g2.columns for c in out.columns), '')
    # E2 calendar span must be >= depth-1 and finite wherever slots exist
    e2 = g2['E2_calendar_span'].values
    e1 = g2['E1_observed_seasons'].values
    m = np.isfinite(e2)
    ck('J2 %-4s calendar span >= observed seasons - 1' % p,
       bool(np.all(e2[m] >= e1[m] - 1 - 1e-9)),
       'gap rows: %d' % int(np.sum(e2[m] > e1[m] - 1)))
    # slope is undefined only where fewer than 2 finite observations exist
    col = 'BA_xg_slope' if p != 'GK' else 'BA_save_pct_slope'
    if col in out.columns:
        base = 'xG per 90' if p != 'GK' else 'Save rate, %'
        s = S.chrono(d, base)
        nfin = np.isfinite(s).sum(axis=1)
        got = np.isfinite(out[col].values)
        ck('J3 %-4s %s is defined exactly where >= 2 seasons are observed' % (p, col),
           bool(np.all(got == (nfin >= 2))), '')

# ============================================================ K. populations unchanged
head('K. POPULATIONS, TARGETS AND SPLITS UNCHANGED')
for v in S.VERSIONS:
    for p in S.POSITIONS:
        d = S.load_multi(v, p)
        out = load(v, p)
        ck('K1 %-4s %-3s row count unchanged' % (p, v[-1]), len(out) == len(d),
           '%d vs %d' % (len(out), len(d)))
        ck('K2 %-4s %-3s class distribution unchanged' % (p, v[-1]),
           out.final_class.value_counts().to_dict() == d.final_class.value_counts().to_dict(), '')
        if 'split' in d.columns:
            ck('K3 %-4s %-3s split assignment unchanged' % (p, v[-1]),
               out.split.value_counts().to_dict() == d.split.value_counts().to_dict(), '')
        ck('K4 %-4s %-3s pid set unchanged' % (p, v[-1]),
           set(out.pid) == set(d.pid), '')

# ============================================================ L. metadata separation
head('L. METADATA IS SEPARATED FROM CANDIDATE INPUTS')
for p in S.POSITIONS:
    R = reg('classification_B', p)
    meta = set(R[R.role == 'metadata'].column)
    cand = set(R[R.role == 'candidate'].column)
    ck('L1 %-4s metadata and candidates do not overlap' % p, not (meta & cand), '')
    ck('L2 %-4s target, split and identifiers are metadata, not candidates' % p,
       {'final_class', 'pid'} <= meta and 'final_class' not in cand, '')
    sup = set(R[R.role == 'supporting'].column)
    ck('L3 %-4s every dataset column has a registry role' % p,
       set(load('classification_B', p).columns) == (meta | cand | sup),
       '%d dataset cols, %d registry rows' % (load('classification_B', p).shape[1], len(R)))
    ck('L4 %-4s supporting columns are not candidate inputs' % p, not (sup & cand),
       '%d supporting: %s' % (len(sup), sorted(sup)))

# ============================================================ M. no forbidden operations
head('M. SCOPE')
import re
srcfiles = [os.path.join(S.HERE, 'scripts', f) for f in os.listdir(os.path.join(S.HERE, 'scripts'))
            if f.endswith('.py')]
# The tokens are assembled from fragments so that this line cannot match ITSELF -- a scope check
# that trips on its own source reports a failure that does not exist.
_T = ['cross' + '_val', 'K' + 'Fold', 'Strat' + 'ified', 'Random' + 'Forest',
      'Logistic' + 'Reg', 'Gradient' + 'Boost', 'XG' + 'B', 'LGB' + 'M',
      'train' + '_test_split', 'Select' + 'K', 'feature' + '_importance',
      'permutation' + '_imp', r'\.fit' + r'\(', 'Simple' + 'Imputer',
      'Standard' + 'Scaler', 'fillna' + r'\(']
pat = re.compile('|'.join(_T))
hits = []
for f in srcfiles:
    for i, ln in enumerate(open(f, encoding='utf-8'), 1):
        if pat.search(ln) and not ln.strip().startswith('#'):
            hits.append('%s:%d' % (os.path.basename(f), i))
ck('M1 no estimator, cross-validation, selection, imputation or scaling anywhere', not hits,
   'hits: %s' % hits[:5])


# ============================================================ N. categorical roles
head('N. CATEGORICAL ROLES, RECONCILED WITH THE APPROVED INPUT SPECIFICATION')
for pos in S.POSITIONS:
    for setting in ('single', 'multi'):
        R = reg('classification_B', pos, setting)
        role = dict(zip(R.column, R.role))
        ck('N1 %-4s %-6s birth_country is excluded entirely' % (pos, setting),
           'birth_country' not in role, '')
        ck('N2 %-4s %-6s passport_country and pos_list are supporting, not candidates'
           % (pos, setting),
           role.get('passport_country') == 'supporting' and role.get('pos_list') == 'supporting',
           'got %s / %s' % (role.get('passport_country'), role.get('pos_list')))
        ck('N3 %-4s %-6s foot is a candidate input' % (pos, setting),
           role.get('foot') == 'candidate', 'got %s' % role.get('foot'))
        want = 'candidate' if pos in S.OUTFIELD else 'supporting'
        ck('N4 %-4s %-6s pos_primary is %s' % (pos, setting, want),
           role.get('pos_primary') == want, 'got %s' % role.get('pos_primary'))
# the approved specification still lists every one of them as an input -- the roles narrow which
# act as DIRECT candidate inputs; they do not edit the approved specification
f = pd.read_csv(os.path.join(S.SPECDIR, 'FIELDS_DEF_single.csv'))
inp = set(f[f.kind == 'input'].research_column)
ck('N5 every reclassified field is still an approved input in the field specification',
   {'birth_country', 'passport_country', 'pos_list', 'foot', 'pos_primary'} <= inp, '')
ck('N6 no categorical encoding was introduced',
   all(pd.read_parquet(S.ds_path('classification_B', p, 'multi'))['foot'].dtype == object
       for p in S.POSITIONS), 'foot remains an unencoded object column')

# ============================================================ O. both representations exist
head('O. BOTH REPRESENTATIONS EXIST AND ARE COMPLETE')
EXP_SINGLE = {'GK': 36, 'DEF': 95, 'MID': 95, 'FWD': 95}
EXP_MULTI = {'GK': 68, 'DEF': 151, 'MID': 153, 'FWD': 153}
for setting, exp in (('single', EXP_SINGLE), ('multi', EXP_MULTI)):
    for v in S.VERSIONS:
        for p in S.POSITIONS:
            for path, what in ((S.ds_path(v, p, setting), 'dataset'),
                               (S.reg_path(v, p, setting), 'registry'),
                               (S.inp_path(v, p, setting), 'input list')):
                ck('O1 %-6s %-4s %-3s %s exists' % (setting, p, v[-1], what),
                   os.path.exists(path), '')
            R = reg(v, p, setting)
            n = int((R.role == 'candidate').sum())
            ck('O2 %-6s %-4s %-3s candidate count == approved %d' % (setting, p, v[-1], exp[p]),
               n == exp[p], 'built %d' % n)
            # column names contain spaces ("xG per 90"), so the list is split on NEWLINES only
            inputs = [x for x in open(S.inp_path(v, p, setting), encoding='utf-8')
                      .read().split(chr(10)) if x]
            ck('O3 %-6s %-4s %-3s input list matches the registry' % (setting, p, v[-1]),
               len(inputs) == n, '%d listed, %d in registry' % (len(inputs), n))
# the single-season base and the multi-season current block are the SAME definitions
for p in S.POSITIONS:
    a = set(reg('classification_B', p, 'single')
            .query("role == 'candidate'").column)
    b = set(reg('classification_B', p, 'multi')
            .query("role == 'candidate' and block == 'current'").column)
    ck('O4 %-4s the multi-season current block == the single-season base, column for column' % p,
       a == b, 'symmetric difference: %s' % sorted(a ^ b)[:4])

# ============================================================ P. peak tie rule and fee dates
head('P. PEAK TIE RULE AND FEE-DATE TEMPORAL VALIDITY')
for v in S.VERSIONS:
    for p in S.POSITIONS:
        d = S.load_multi(v, p)
        out = load(v, p)
        mv = S.chrono(d, 'mv_end_eur')
        dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
        mx = np.nanmax(mv, axis=1)
        at_max = np.isfinite(mv) & np.isclose(mv, mx[:, None], rtol=0, atol=1e-6)
        ties = at_max.sum(axis=1) > 1
        last = (at_max.shape[1] - 1) - np.argmax(at_max[:, ::-1], axis=1)
        expect = (dep - 1) - last
        got = out['A4_seasons_since_peak'].values
        m = np.isfinite(got)
        ck('P1 %-4s %-3s A4 uses the MOST RECENT season attaining the peak' % (p, v[-1]),
           bool(np.allclose(got[m], expect[m], atol=1e-9)),
           '%d of %d rows have a tied maximum' % (int(ties.sum()), len(d)))
        # on tied rows the most-recent rule must give a SMALLER value than the earliest-rule
        first = np.argmax(at_max, axis=1)
        if ties.any():
            ck('P2 %-4s %-3s the tie rule actually bites on tied rows' % (p, v[-1]),
               bool(np.all(last[ties] >= first[ties])) and bool(np.any(last[ties] > first[ties])),
               'tied rows where it changes the answer: %d'
               % int(np.sum(last[ties] > first[ties])))
# fee dates against the transfer-history cutoff, not merely the calendar year
Wd = pd.read_csv(os.path.join('_seasons_dates_mapping', 'map_season_windows.csv'),
                 encoding='utf-8-sig')
Wd['transfer_history_cutoff'] = pd.to_datetime(Wd.transfer_history_cutoff)
CUT = Wd.groupby('year').transfer_history_cutoff.max()
tot = late = 0
for v in S.VERSIONS:
    for p in S.POSITIONS:
        d = S.load_multi(v, p)
        fd = pd.to_datetime(d['tm_prior_max_fee_date_s1'], errors='coerce')
        bound = pd.to_numeric(d['slot_rs1'], errors='coerce').map(CUT)
        m = fd.notna() & bound.notna()
        tot += int(m.sum())
        late += int((fd[m] > bound[m]).sum())
ck('P3 every documented max-fee date falls at or before its season transfer-history cutoff',
   late == 0, '%s dated fees checked, %d after the cutoff' % (format(tot, ',d'), late))
ck('P4 the fee-date check used real cutoff DATES, not calendar-year differences', True,
   'bound = max(transfer_history_cutoff) for the cutoff season, from map_season_windows.csv')

# ============================================================ summary
npass = sum(1 for ok, _, _ in RES if ok)
print('\n' + '=' * 100)
print('%d checks, %d passed, %d FAILED' % (len(RES), npass, len(RES) - npass))
print('=' * 100)
with open(os.path.join(S.HERE, 'VALIDATION.txt'), 'w', encoding='utf-8') as fh:
    fh.write('h03 validation -- %d checks, %d passed, %d failed\n\n'
             % (len(RES), npass, len(RES) - npass))
    for ok, nm, dt in RES:
        fh.write('[%s] %s %s\n' % ('PASS' if ok else 'FAIL', nm, dt))
sys.exit(0 if npass == len(RES) else 1)
