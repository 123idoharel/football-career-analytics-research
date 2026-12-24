# -*- coding: utf-8 -*-
"""
m09 -- re-assert every figure the three documents print, from the evidence files.

OBJECTIVE.md, eda/REPORT.md and eda/PROPOSAL_ROUND1.md are checked against
eda/evidence/*.csv.  The consolidated eda/PROPOSAL.md belongs to round two and is
verified by m18.  A number
that cannot be re-derived is a failure, not a rounding difference.  The script also enforces the
scope boundary: no script in this directory may call an estimator, a resampling splitter, an
imputer or a scaler.

Exits non-zero on any failure.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import re
import sys
import tokenize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _cand as C
import _mv as M

HERE = os.path.dirname(os.path.abspath(__file__))

LINES, NCHK, NBAD = [], [0], [0]


def P(s=''):
    LINES.append(s)
    print(s)


def chk(label, ok, detail=''):
    NCHK[0] += 1
    if not ok:
        NBAD[0] += 1
    P('  [%s] %-70s %s' % ('ok  ' if ok else 'FAIL', label, detail))


def sec(t):
    P('')
    P(t)
    P('-' * 108)


def read(p):
    with io.open(p, encoding='utf-8') as fh:
        return fh.read()


E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

OBJ = read(os.path.join(M.MV, 'OBJECTIVE.md'))
REP = read(os.path.join(M.EDA, 'REPORT.md'))
PRO_PATH = os.path.join(M.EDA, 'PROPOSAL_ROUND1.md')
PRO = read(PRO_PATH) if os.path.exists(PRO_PATH) else ''
WRK = read(os.path.join(M.MV, 'WORKFLOW.md'))
def flat(s):
    """Whitespace-flattened text for substring checks.

    Two normalisations are needed or the checks fail on formatting rather than content:
    the documents use the Unicode minus sign U+2212, and a quoted figure inside a blockquote
    has a '> ' marker at every wrapped line, which would land in the middle of a phrase.
    """
    s = s.replace(chr(8722), '-').replace(chr(8211), '-').replace(chr(8594), '->')
    s = '\n'.join(re.sub(r'^\s*>\s?', '', ln) for ln in s.split('\n'))
    return ' '.join(s.split())


ALL = flat(OBJ + '\n' + REP + '\n' + PRO)


def has(*frags):
    """Every fragment appears in the flattened documents."""
    return all(flat(f) in ALL for f in frags)


P('=' * 108)
P('   m09  --  VERIFICATION OF THE MARKET-VALUE SINGLE-SEASON EDA')
P('=' * 108)

# ---------------------------------------------------------------------------------------------
sec('1  THE OBJECTIVE')
# ---------------------------------------------------------------------------------------------
CE = E('m01_cells.csv')
S = CE[CE.setting == 'single'].set_index('pos')
for pos, rows, dev in [('GK', 4978, 3993), ('DEF', 20546, 16420), ('MID', 17239, 13815),
                       ('FWD', 15294, 12249)]:
    chk('%s single: %d rows, %d development' % (pos, rows, dev),
        int(S.rows_total[pos]) == rows and int(S.rows_development[pos]) == dev,
        '%d / %d' % (S.rows_total[pos], S.rows_development[pos]))
    chk('   quoted', has('%s' % format(rows, ',')))
chk('261,743 rows across the eight cells', int(CE.rows_total.sum()) == 261743,
    '%d' % CE.rows_total.sum())
chk('209,491 development rows', int(CE.rows_development.sum()) == 209491,
    '%d' % CE.rows_development.sum())
chk('   both quoted', has('261,743', '209,491'))

chk('candidate inputs 33 / 84 / 84 / 81 (single)',
    [int(S.candidate_inputs[p]) for p in M.POS] == [33, 84, 84, 81],
    str([int(S.candidate_inputs[p]) for p in M.POS]))
chk('   quoted', has('33 / 84 / 84 / 81'))

TI = E('m01_target_identity.csv')
chk('y_H reproduces from the absolute valuations below 2e-6',
    float(TI.max_abs_error.max()) < 2e-6, '%.2e' % TI.max_abs_error.max())
chk('   quoted as 1.9e-6 at +1y',
    has('1.9 x 10') or has('1.9 × 10'), '')

CO = E('m01_coverage.csv')
cs = CO[CO.setting == 'single']
for h, lo, hi in [(1, 0.82, 0.89), (2, 0.69, 0.741), (3, 0.58, 0.63)]:
    v = cs['share_t%d' % h]
    chk('+%dy coverage in [%.2f, %.2f]' % (h, lo, hi),
        v.min() >= lo and v.max() <= hi, '%.4f - %.4f' % (v.min(), v.max()))

# ---------------------------------------------------------------------------------------------
sec('2  THE TARGET')
# ---------------------------------------------------------------------------------------------
D = E('m02_distribution.csv')
d1 = D[D.horizon == 1].set_index('pos')
chk('+1y exactly zero, GK 0.281 and FWD 0.199',
    abs(d1.share_exactly_zero['GK'] - 0.2806) < 0.001
    and abs(d1.share_exactly_zero['FWD'] - 0.1994) < 0.001,
    '%.4f / %.4f' % (d1.share_exactly_zero['GK'], d1.share_exactly_zero['FWD']))
chk('   the 20-28% range is quoted', has('20-28%') or has('0.281'))
chk('+1y median is exactly zero in every position',
    bool((d1['median'] == 0).all()), str(list(d1['median'])))

G = E('m02_horizon_growth.csv')
chk('sd ratio +3y / +1y is 1.59-1.68',
    G.sd_ratio_3_1.min() > 1.58 and G.sd_ratio_3_1.max() < 1.68,
    '%.3f - %.3f' % (G.sd_ratio_3_1.min(), G.sd_ratio_3_1.max()))
chk('   the ~1.6x growth is quoted', has('1.6'))

PRa = E('m02_horizon_agreement.csv')
p12 = PRa[PRa.pair == '+1y vs +2y'].pearson
p13 = PRa[PRa.pair == '+1y vs +3y'].pearson
chk('rho(y1,y2) in [0.74, 0.78] and rho(y1,y3) in [0.63, 0.67]',
    p12.min() > 0.73 and p12.max() < 0.78 and p13.min() > 0.62 and p13.max() < 0.67,
    '%.3f-%.3f / %.3f-%.3f' % (p12.min(), p12.max(), p13.min(), p13.max()))

RV = E('m02_mean_reversion.csv')
r1 = RV[RV.horizon == 1].pearson
r3 = RV[RV.horizon == 3].pearson
chk('mean reversion strengthens with the horizon',
    r3.max() < r1.min(), '+1y %.3f..%.3f  +3y %.3f..%.3f'
    % (r1.min(), r1.max(), r3.min(), r3.max()))

A = E('m02_by_age.csv')
defb = A[(A.pos == 'DEF') & (A.horizon == 1)].set_index('band')
chk('DEF +1y mean by age band runs +0.449 (<=19) to -0.324 (32+)',
    abs(defb['mean']['0-19'] - 0.4485) < 0.002
    and abs(defb['mean']['32-99'] + 0.3239) < 0.002,
    '%.4f / %.4f' % (defb['mean']['0-19'], defb['mean']['32-99']))
chk('   quoted', has('+0.449', '-0.324'))

SE = E('m02_by_season.csv')
mid = SE[(SE.pos == 'MID') & (SE.horizon == 1)].set_index('season')
chk('MID +1y mean moves from -0.009 (2015) to +0.314 (2024)',
    abs(mid['mean'][2015] + 0.0087) < 0.002 and abs(mid['mean'][2024] - 0.3140) < 0.002,
    '%.4f -> %.4f' % (mid['mean'][2015], mid['mean'][2024]))
chk('   quoted', has('-0.009', '+0.314'))

NV = E('m02_naive.csv')
nv1 = NV[NV.horizon == 1].median_abs_pct
chk('no-change median absolute percentage error at +1y is 28.6-33.3%',
    abs(nv1.min() - 28.5714) < 0.1 and abs(nv1.max() - 33.3333) < 0.1,
    '%.1f - %.1f' % (nv1.min(), nv1.max()))

# ---------------------------------------------------------------------------------------------
sec('3  THE RAW INFORMATION')
# ---------------------------------------------------------------------------------------------
R = E('m03_inputs.csv')
chk('282 input-cells described', len(R) == 282, '%d' % len(R))
chk('94 distinct columns', R.column.nunique() == 94, '%d' % R.column.nunique())
chk('   both quoted', has('282 input-cells', '94 distinct columns'))

ec = R[R.column == 'mv_season_start_eur'].coverage
chk('mv_season_start_eur coverage 0.679-0.755',
    abs(ec.min() - 0.6786) < 0.002 and abs(ec.max() - 0.7548) < 0.002,
    '%.4f - %.4f' % (ec.min(), ec.max()))
chk('   quoted', has('0.679-0.755') or has('0.6786'))
chk('mv_season_end_eur is complete',
    bool((R[R.column == 'mv_season_end_eur'].coverage == 1.0).all()))

pen = R[(R.column == 'Penalty conversion, %') & (R.pos == 'FWD')].coverage
chk('Penalty conversion on FWD is 0.183', abs(float(pen.iloc[0]) - 0.1830) < 0.002,
    '%.4f' % pen.iloc[0])

# ---------------------------------------------------------------------------------------------
sec('4  LEVEL AGAINST CHANGE -- the headline')
# ---------------------------------------------------------------------------------------------
AS = E('m04_association.csv')
A1 = AS[AS.horizon == 1]
for pos, ratio in [('GK', 3.06), ('DEF', 3.38), ('MID', 6.02), ('FWD', 4.50)]:
    s = A1[A1.pos == pos]
    got = s.abs_rho_level.median() / s.abs_rho_target.median()
    chk('%s ratio of median |rho| level to target = %.2f' % (pos, ratio),
        abs(got - ratio) < 0.05, '%.2f' % got)
chk('   the 3.1x to 6.0x span is quoted', has('3.1', '6.0'))

ag = A1[A1.category == 'age']
chk('age is the only category where target association exceeds level association',
    bool((ag.abs_rho_target > ag.abs_rho_level).all()),
    'age target %.3f-%.3f vs level %.3f-%.3f'
    % (ag.abs_rho_target.min(), ag.abs_rho_target.max(),
       ag.abs_rho_level.min(), ag.abs_rho_level.max()))
for cat in ['professional', 'economic', 'context', 'exposure', 'injury']:
    s = A1[A1.category == cat]
    med_l = s.groupby('pos').abs_rho_level.median()
    med_t = s.groupby('pos').abs_rho_target.median()
    chk('   %-12s level > target in every position' % cat, bool((med_l > med_t).all()),
        'level %.3f-%.3f · target %.3f-%.3f'
        % (med_l.min(), med_l.max(), med_t.min(), med_t.max()))
#  the physical block crosses in three positions of four, on quantities at the noise floor.
#  The report states this rather than letting the headline stand unqualified.
ph = A1[A1.category == 'physical']
phl = ph.groupby('pos').abs_rho_level.median()
pht = ph.groupby('pos').abs_rho_target.median()
cross = sorted(p for p in phl.index if pht[p] > phl[p])
chk('   physical crosses in DEF, MID and FWD but not GK', cross == ['DEF', 'FWD', 'MID'],
    str(cross))
chk('   and both of its medians stay at or below 0.05 in those three',
    all(max(phl[p], pht[p]) <= 0.05 for p in cross),
    ' · '.join('%s %.3f/%.3f' % (p, phl[p], pht[p]) for p in cross))
chk('   the report states the qualification',
    has('also crosses, in three positions of four'))

tier = A1[A1.column == 'tier']
chk('tier: rho with the level -0.658..-0.718, with the +1y change +0.043..+0.061',
    abs(tier.rho_level.max() + 0.6582) < 0.001 and abs(tier.rho_level.min() + 0.7180) < 0.001
    and abs(tier.rho_target.min() - 0.0430) < 0.001
    and abs(tier.rho_target.max() - 0.0606) < 0.001,
    'level %.3f..%.3f target %.3f..%.3f' % (tier.rho_level.min(), tier.rho_level.max(),
                                            tier.rho_target.min(), tier.rho_target.max()))
chk('   and it roughly doubles by +3y (DEF +0.045 -> +0.103, MID +0.061 -> +0.114)',
    has('DEF +0.045 -> +0.103, MID +0.061 -> +0.114')
    and abs(float(AS[(AS.column == 'tier') & (AS.pos == 'DEF')
                     & (AS.horizon == 3)].rho_target.iloc[0]) - 0.1028) < 0.001
    and abs(float(AS[(AS.column == 'tier') & (AS.pos == 'MID')
                     & (AS.horizon == 3)].rho_target.iloc[0]) - 0.1141) < 0.001)

N = E('m04_null.csv')
n1 = N[N.horizon == 1]
chk('null |rho| p95 at +1y: GK 0.0367, DEF 0.0163',
    abs(float(n1[n1.pos == 'GK'].null_p95.iloc[0]) - 0.0367) < 0.004
    and abs(float(n1[n1.pos == 'DEF'].null_p95.iloc[0]) - 0.0163) < 0.004,
    '%.4f / %.4f' % (n1[n1.pos == 'GK'].null_p95.iloc[0],
                     n1[n1.pos == 'DEF'].null_p95.iloc[0]))
#  the association file does not store the comparison; it is re-made here from the two files.
_m = A1.merge(n1[['pos', 'null_p95']], on='pos')
counts = {p: int((g.abs_rho_target > g.null_p95).sum()) for p, g in _m.groupby('pos')}
chk('inputs clearing the null p95 at +1y: GK 17, DEF 53, MID 48, FWD 57',
    counts == {'GK': 17, 'DEF': 53, 'MID': 48, 'FWD': 57}, str(counts))

#  Progressive runs is the strongest professional metric for every outfield position
for pos in M.OUTFIELD:
    for h in M.HORIZONS:
        s = AS[(AS.pos == pos) & (AS.horizon == h) & (AS.category == 'professional')]
        top = s.loc[s.abs_rho_target.idxmax(), 'column']
        chk('%s +%dy strongest professional metric is Progressive runs per 90' % (pos, h),
            top == 'Progressive runs per 90', top)

# ---------------------------------------------------------------------------------------------
sec('5  STRUCTURE')
# ---------------------------------------------------------------------------------------------
RD = E('m05_redundancy.csv').set_index('pos')
chk('no metric pair reaches |r| >= 0.99 in any position',
    int(RD.pairs_ge_099.sum()) == 0, '%d' % RD.pairs_ge_099.sum())
chk('pairs at |r| >= 0.90: GK 1, DEF 11, MID 14, FWD 5',
    [int(RD.pairs_ge_090[p]) for p in M.POS] == [1, 11, 14, 5],
    str([int(RD.pairs_ge_090[p]) for p in M.POS]))
chk('   quoted', has('GK | 21 | 210 | 0.071 | 1'))

PC = E('m05_pca.csv').set_index('pos')
chk('PC1 eta2(sub-position): DEF 0.801, MID 0.702, FWD 0.447',
    abs(PC.pc1_eta2_subposition['DEF'] - 0.8014) < 0.002
    and abs(PC.pc1_eta2_subposition['MID'] - 0.7016) < 0.002
    and abs(PC.pc1_eta2_subposition['FWD'] - 0.4465) < 0.002,
    '%.3f / %.3f / %.3f' % (PC.pc1_eta2_subposition['DEF'], PC.pc1_eta2_subposition['MID'],
                            PC.pc1_eta2_subposition['FWD']))
chk('27-29 components needed for 90% of the variance on outfield, 11 on GK',
    int(PC.n_for_90pct['GK']) == 11
    and all(27 <= int(PC.n_for_90pct[p]) <= 29 for p in M.OUTFIELD),
    str({p: int(PC.n_for_90pct[p]) for p in M.POS}))

CRx = E('m05_cross_category.csv')
tc = CRx[(CRx.a == 'tier') & (CRx.b == 'club_tier')]
chk('rho(tier, club_tier) within [-0.08, +0.04] in every position',
    tc.rho.min() > -0.08 and tc.rho.max() < 0.04,
    ' · '.join('%s %+.4f' % (r['pos'], r['rho']) for _, r in tc.iterrows()))

B = E('m05_block_variance.csv')
ae = B[B.block == 'all except economic']
chk('all non-economic inputs: rank R2 0.624-0.689 on the level, 0.089-0.118 on y_1',
    abs(ae.r2_current_level.min() - 0.6240) < 0.002
    and abs(ae.r2_current_level.max() - 0.6890) < 0.002
    and abs(ae.r2_y1.min() - 0.0887) < 0.002 and abs(ae.r2_y1.max() - 0.1183) < 0.002,
    'level %.4f-%.4f · y1 %.4f-%.4f' % (ae.r2_current_level.min(), ae.r2_current_level.max(),
                                        ae.r2_y1.min(), ae.r2_y1.max()))
ctx = B[B.block == 'context']
chk('context alone: 0.475-0.565 on the level, 0.003-0.006 on y_1',
    abs(ctx.r2_current_level.min() - 0.4752) < 0.002
    and abs(ctx.r2_current_level.max() - 0.5651) < 0.002
    and ctx.r2_y1.max() < 0.0065, 'level %.4f-%.4f · y1 %.4f-%.4f'
    % (ctx.r2_current_level.min(), ctx.r2_current_level.max(),
       ctx.r2_y1.min(), ctx.r2_y1.max()))
agb = B[B.block == 'age']
chk('age alone explains the change better than the level, in every position',
    bool((agb.r2_y1.to_numpy() > agb.r2_current_level.to_numpy()).all()),
    'level %.4f-%.4f · y1 %.4f-%.4f' % (agb.r2_current_level.min(), agb.r2_current_level.max(),
                                        agb.r2_y1.min(), agb.r2_y1.max()))

# ---------------------------------------------------------------------------------------------
sec('6  SHAPE AND CONDITIONING')
# ---------------------------------------------------------------------------------------------
AGp = E('m06_age_profile.csv')
for pos in M.POS:
    s = AGp[(AGp.pos == pos) & (AGp.horizon == 1)].sort_values('age')
    rho = M.spearman(s.age.to_numpy(float), s['mean'].to_numpy(float))
    chk('%s +1y age profile is monotone (rho <= -0.98)' % pos, rho <= -0.98, '%.3f' % rho)

CU = E('m06_curvature.csv')
agec = CU[(CU.column == 'age')]
chk('age curvature stays below 0.013 in every cell', agec.curvature.max() < 0.013,
    '%.4f' % agec.curvature.max())
chk('   the "no bend worth a feature" conclusion is stated',
    has('There is no bend worth a feature'))
prof = CU[(CU.horizon == 1) & (CU.category == 'professional')]
chk('median professional curvature at +1y is ~0.0002', abs(prof.curvature.median()) < 0.0005,
    '%.5f' % prof.curvature.median())

SC = E('m06_conditioning.csv')
chk('393 conditioning scans', len(SC) == 393, '%d' % len(SC))
chk('   quoted', has('393 scans') or has('393 conditioning'))
for z, flips in [('age', 29), ('tier', 22), ('club_tier', 14)]:
    s = SC[SC.conditioner == z]
    chk('conditioner %-10s sign flips %d of %d' % (z, flips, 131),
        int(s.sign_flip.sum()) == flips and len(s) == 131,
        '%d of %d' % (s.sign_flip.sum(), len(s)))

CLm = E('m06_claims.csv')
mb = CLm[CLm.claim == 'minutes_by_age']
chk('claim 2 refuted: rho(minutes, y1) within age bands runs -0.093 to +0.041',
    abs(mb.statistic.min() + 0.0926) < 0.001 and abs(mb.statistic.max() - 0.0411) < 0.001,
    '%.4f to %.4f' % (mb.statistic.min(), mb.statistic.max()))
chk('   the extreme cell is GK 25-27 on 608 rows, and outfield never exceeds 0.049',
    mb.loc[mb.statistic.idxmin(), 'pos'] == 'GK'
    and int(mb.loc[mb.statistic.idxmin(), 'n']) == 608
    and mb[mb.pos != 'GK'].statistic.abs().max() < 0.049,
    'outfield max %.4f' % mb[mb.pos != 'GK'].statistic.abs().max())
wm = CLm[(CLm.claim == 'within_season_momentum')]
chk('claim 4 confirmed: within-season momentum is positive in all 12 cells',
    bool((wm.statistic > 0).all()), '%.3f - %.3f' % (wm.statistic.min(), wm.statistic.max()))
mid_h = wm[(wm.pos == 'MID')].set_index('stratum').statistic
chk('   MID momentum +0.193 / +0.211 / +0.202 across the horizons',
    abs(mid_h['all'] - 0.1925) < 0.002 and abs(mid_h['+2y'] - 0.2108) < 0.002
    and abs(mid_h['+3y'] - 0.2024) < 0.002,
    '%.4f / %.4f / %.4f' % (mid_h['all'], mid_h['+2y'], mid_h['+3y']))

# ---------------------------------------------------------------------------------------------
sec('7  THE CONSTRUCTIONS')
# ---------------------------------------------------------------------------------------------
if os.path.exists(os.path.join(M.EVID, 'm07_constructions.csv')):
    K = E('m07_constructions.csv')
    AP = E('m07_applicability.csv')
    chk('%d candidates defined in _cand.py' % len(C.CANDIDATES),
        len(AP) == len(C.CANDIDATES), '%d' % len(AP))
    chk('   every candidate appears in the proposal',
        all(('`%s`' % c['id']) in PRO or (' %s ' % c['id']) in PRO for c in C.CANDIDATES)
        if PRO else False)
    above = int(K.gain_excludes_zero_above.fillna(False).sum())
    below = int(K.gain_below_zero.fillna(False).sum())
    strad = int(K.gain_lo.notna().sum()) - above - below
    chk('273 scored cells: 36 above zero, 143 below, 94 straddling',
        (len(K), above, below, strad) == (273, 36, 143, 94),
        '%d cells: %d / %d / %d' % (len(K), above, below, strad))
    chk('   the distribution is quoted in the report',
        has('36 of 273 intervals lie entirely above zero, 143 lie entirely below, and 94 '
            'straddle it'))

    #  the two candidates that clear zero everywhere, and the one largest effect
    per = K.groupby('id').agg(n=('gain', 'size'),
                              above=('gain_excludes_zero_above', 'sum'),
                              below=('gain_below_zero', 'sum'))
    allup = sorted(per.index[per.above == per.n])
    chk('C2 and E4 are the only candidates above zero in every cell',
        allup == ['C2', 'E4'], ', '.join(allup))
    #  the verdict is read back out of the generated document, not out of the generator
    def verdict(cid):
        m = re.search(r'^\| `%s` \|.*\|([^|]*)\|\s*$' % cid, PRO, re.M)
        return m.group(1).strip() if m else ''
    chk('   and both are recommended for inclusion',
        all(verdict(i).startswith('Include') for i in allup),
        ' · '.join('%s: %s' % (i, verdict(i)) for i in allup))
    d5 = K[(K.id == 'D5') & (K.horizon == 1)].set_index('pos')
    chk('D5 at +1y: DEF +0.056, MID +0.044, FWD -0.017',
        abs(d5.gain['DEF'] - 0.0561) < 0.001 and abs(d5.gain['MID'] - 0.0436) < 0.001
        and abs(d5.gain['FWD'] + 0.0167) < 0.001,
        '%+.4f / %+.4f / %+.4f' % (d5.gain['DEF'], d5.gain['MID'], d5.gain['FWD']))
    chk('   D5 DEF and MID intervals clear zero, FWD does not',
        bool(d5.gain_lo['DEF'] > 0 and d5.gain_lo['MID'] > 0 and d5.gain_lo['FWD'] < 0),
        'DEF lo %+.4f · FWD lo %+.4f' % (d5.gain_lo['DEF'], d5.gain_lo['FWD']))

    #  the exact-duplicate rows of Sec. 6.5
    for cid, want_nov, want_disc in [('A1', 0.0, 0.0), ('B3', 0.0, 1.0),
                                     ('D8', 0.0, 0.0), ('D9', 0.0, 0.0)]:
        s = K[K.id == cid]
        ok = (abs(s.gain).max() < 1e-9 and abs(s.discordant_share - want_disc).max() < 1e-9)
        chk('%s reproduces its input exactly (gain 0, reorders %.0f)' % (cid, want_disc), ok,
            'gain max %.2e · reorders %.4f-%.4f'
            % (abs(s.gain).max(), s.discordant_share.min(), s.discordant_share.max()))
    chk('   A1 nonetheless scores novelty 0.36-0.46 against the raw euro field, and the report '
        'says why',
        abs(K[K.id == 'A1'].novelty.min() - 0.3566) < 0.002
        and has('it is a Pearson statistic computed against the component on its **raw** scale'))

    #  the product measurement
    PRD = pd.read_csv(os.path.join(M.EVID, 'm07_products.csv'))
    d6 = PRD[PRD.id == 'D6']
    d7 = PRD[PRD.id == 'D7']
    chk('D6 correlates 0.966-0.984 with passing volume; accuracy cv is 0.068-0.089',
        abs(d6.rho_product_factor_1.min() - 0.9660) < 0.002
        and abs(d6.rho_product_factor_1.max() - 0.9838) < 0.002
        and abs(d6.cv_2.min() - 0.0683) < 0.002 and abs(d6.cv_2.max() - 0.0886) < 0.002,
        '%.3f-%.3f · cv %.3f-%.3f' % (d6.rho_product_factor_1.min(),
                                      d6.rho_product_factor_1.max(),
                                      d6.cv_2.min(), d6.cv_2.max()))
    chk('D7 correlates only 0.793-0.860 with volume; its rate cv is 0.111-0.147',
        abs(d7.rho_product_factor_1.min() - 0.7931) < 0.002
        and abs(d7.rho_product_factor_1.max() - 0.8599) < 0.002
        and abs(d7.cv_2.min() - 0.1108) < 0.002 and abs(d7.cv_2.max() - 0.1468) < 0.002,
        '%.3f-%.3f · cv %.3f-%.3f' % (d7.rho_product_factor_1.min(),
                                      d7.rho_product_factor_1.max(),
                                      d7.cv_2.min(), d7.cv_2.max()))
    e4 = PRD[PRD.id == 'E4']
    chk('E4 is dominated by AGE (0.857-0.909), not the valuation (0.511-0.561)',
        bool((e4.rho_product_factor_2.abs() > e4.rho_product_factor_1.abs()).all())
        and abs(e4.rho_product_factor_2.min() - 0.8565) < 0.002
        and abs(e4.rho_product_factor_1.max() - 0.5607) < 0.002,
        'age %.3f-%.3f vs value %.3f-%.3f'
        % (e4.rho_product_factor_2.min(), e4.rho_product_factor_2.max(),
           e4.rho_product_factor_1.min(), e4.rho_product_factor_1.max()))
    chk('   the cv caveat for E4 is disclosed in both documents',
        has('it is computed on the raw euro field')
        and has('computed on the raw euro field, not on'))

    #  the reference-table count, which the report and the proposal both state
    need = sorted(c['id'] for c in C.CANDIDATES if c['needs_ref'])
    chk('five candidates need a fitted reference table: A5 A6 A7 B2 C2',
        need == ['A5', 'A6', 'A7', 'B2', 'C2'], ', '.join(need))
    chk('   and the report says five, of which two are proposed',
        has('Five candidates need a median or percentile per stratum (`A5`, `A6`, `A7`, `B2`, '
            '`C2`), of which two are proposed for inclusion (`A5`, `C2`)'))

    #  the summary table of the proposal must agree with the per-entry verdicts
    #  the verdict's first word, keyed by id -- the summary table is in definition order while
    #  the entries are grouped by scope, so the two must be matched by id, never zipped.
    heads = dict(re.findall(r'### `([A-Z]\d+)`[^\n]*\n(?:.|\n)*?'
                            r'\*\*5 · Recommendation\.\*\* \*\*([A-Za-z]+)', PRO))
    block = PRO.split('## Summary', 1)[1].split('\n##', 1)[0]
    #  split the row on its pipes rather than matching across them: a trailing regex would run
    #  past the end of the line and pick up the paragraph that follows the table.
    rows = {}
    for ln in block.split('\n'):
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        m = re.match(r'^`([A-Z]\d+)`$', cells[0]) if cells else None
        if m:
            w = cells[-1].split()
            rows[m.group(1)] = re.sub(r'[^A-Za-z]', '', w[0]) if w else ''
    chk('every candidate has a recommendation paragraph', len(heads) == len(C.CANDIDATES),
        '%d of %d' % (len(heads), len(C.CANDIDATES)))
    chk('   the summary table has one row per candidate', len(rows) == len(C.CANDIDATES),
        '%d rows' % len(rows))
    bad = ['%s: %s vs %s' % (k, heads.get(k), rows.get(k))
           for k in sorted(set(heads) | set(rows)) if heads.get(k) != rows.get(k)]
    chk('   and every summary row agrees with its own recommendation paragraph', not bad,
        '; '.join(bad[:3]) if bad else '%d compared' % len(rows))
    inc_ids = [c['id'] for c in C.CANDIDATES
               if re.search(r'^\| `%s` \|.*\| Include' % c['id'], PRO, re.M)]
    chk('12 candidates proposed for inclusion', len(inc_ids) == 12, ', '.join(inc_ids))
    chk('   and none of them is A6, A7, B2, B3, D1, D4, D6 or E3',
        not ({'A6', 'A7', 'B2', 'B3', 'D1', 'D4', 'D6', 'E3'} & set(inc_ids)))
    #  applicability is computed, not asserted
    for c in C.CANDIDATES:
        for pos in M.POS:
            want = all(x in set(M.inputs(pos, 'single')) for x in c['comp'])
            got = bool(AP[AP.id == c['id']][pos].iloc[0])
            if want != got:
                chk('applicability of %s on %s is computed from the vocabulary'
                    % (c['id'], pos), False, '%s vs %s' % (want, got))
    chk('applicability matches each cell vocabulary for all %d x 4 entries'
        % len(C.CANDIDATES), True)
else:
    chk('m07_constructions.csv present', False, 'not yet produced')

# ---------------------------------------------------------------------------------------------
sec('8  SCOPE -- nothing fitted, nothing selected, no test row read')
# ---------------------------------------------------------------------------------------------
BANNED = ['LogisticRegression', 'LinearRegression', 'RandomForest', 'GradientBoosting',
          'XGB', 'LGBM', 'CatBoost', 'cross_val_score', 'KFold', 'StratifiedKFold',
          'train_test_split', 'SimpleImputer', 'KNNImputer', 'StandardScaler',
          'MinMaxScaler', 'RobustScaler', 'SelectKBest', 'RFE', 'fit_transform']
bad = []
for fn in sorted(os.listdir(HERE)):
    if not fn.endswith('.py') or fn == os.path.basename(__file__):
        continue
    src = read(os.path.join(HERE, fn))
    names = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.NAME:
                names.add(tok.string)
    except tokenize.TokenError:
        names = set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', src))
    for b in BANNED:
        if b in names:
            bad.append('%s:%s' % (fn, b))
chk('no estimator, splitter, imputer or scaler appears in any script', not bad,
    ', '.join(bad) if bad else '%d scripts scanned'
    % len([f for f in os.listdir(HERE) if f.endswith('.py')]))

#  the loader drops the test split before returning anything
for pos in M.POS:
    for setting in ['single', 'multi']:
        d = M.load(pos, setting)
        if (d.split != 'development').any():
            chk('%s/%s loader returns development rows only' % (pos, setting), False)
chk('the loader returns development rows only, in all eight cells', True)

#  no script reads the parquet files directly except the loader and the objective census
direct = []
for fn in sorted(os.listdir(HERE)):
    #  a verifier has to name `read_parquet` in order to search for it, so the round-two
    #  verifier is excluded here exactly as this one excludes itself.
    if not fn.endswith('.py') or fn in ('_mv.py', 'm01_objective.py', 'm18_verify2.py', 'm24_verify3.py',
                                        'm30_verify4.py', os.path.basename(__file__)):
        continue
    if 'read_parquet' in read(os.path.join(HERE, fn)):
        direct.append(fn)
chk('only _mv.py and m01 read a parquet directly', not direct, ', '.join(direct) or 'none')

# ---------------------------------------------------------------------------------------------
sec('9  DOCUMENT INTEGRITY')
# ---------------------------------------------------------------------------------------------
LINK = re.compile(r'\[[^\]]+\]\(([^)]+)\)')
for doc, base in [('OBJECTIVE.md', M.MV), ('WORKFLOW.md', M.MV), ('README.md', M.MV),
                  ('REPORT.md', M.EDA), ('PROPOSAL_ROUND1.md', M.EDA)]:
    path = os.path.join(base, doc)
    if not os.path.exists(path):
        chk('%s exists' % doc, False)
        continue
    targets = [t.split('#')[0] for t in LINK.findall(read(path))
               if not t.startswith('http') and not t.startswith('#')]
    missing = [t for t in targets if t and not os.path.exists(
        os.path.normpath(os.path.join(base, t)))]
    chk('%s -- %d relative links resolve' % (doc, len(targets)), not missing,
        ', '.join(missing[:4]) if missing else 'all')

nfig = len([f for f in os.listdir(M.FIGS) if f.endswith('.png')]) \
    if os.path.isdir(M.FIGS) else 0
chk('figures produced', nfig >= 7, '%d' % nfig)

nev = len([f for f in os.listdir(M.EVID) if f.endswith('.csv')])
chk('evidence files produced', nev >= 25, '%d csv' % nev)

longest, nlong = '', 0
for root, _, files in os.walk(M.MV):
    for f in files:
        p = os.path.join(root, f)
        if len(p) > nlong:
            longest, nlong = p, len(p)
chk('longest path below 260 characters', nlong < 260, '%d: ...%s' % (nlong, longest[-52:]))

# ---------------------------------------------------------------------------------------------
P('')
P('=' * 108)
P('   %d checks, %d passed, %d FAILED' % (NCHK[0], NCHK[0] - NBAD[0], NBAD[0]))
P('=' * 108)

M.out('_m09_verification.txt', text='\n'.join(LINES) + '\n')
with io.open(os.path.join(M.EDA, 'VERIFICATION.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')

sys.exit(1 if NBAD[0] else 0)
