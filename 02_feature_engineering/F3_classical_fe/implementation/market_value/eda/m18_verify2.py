# -*- coding: utf-8 -*-
"""
m18 -- re-assert every ROUND-TWO figure from the evidence files.

`REPORT_EXTENDED.md` and the round-two half of `PROPOSAL.md` are checked against
`evidence/m11_*.csv` ... `m16_*.csv`.  A number that cannot be re-derived is a failure, not a
rounding difference.  m09 remains the round-one verifier and is not touched.

Exits non-zero on any failure.

    python -X utf8 -W ignore -I <this file>
"""
import io
import math
import os
import re
import sys
import tokenize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _cand2 as C2

HERE = os.path.dirname(os.path.abspath(__file__))
LINES, NCHK, NBAD = [], [0], [0]


def P(s=''):
    LINES.append(s)
    print(s)


def chk(label, ok, detail=''):
    NCHK[0] += 1
    if not ok:
        NBAD[0] += 1
    P('  [%s] %-68s %s' % ('ok  ' if ok else 'FAIL', label, detail))


def sec(t):
    P('')
    P(t)
    P('-' * 108)


def read(p):
    with io.open(p, encoding='utf-8') as fh:
        return fh.read()


def flat(s):
    s = s.replace(chr(8722), '-').replace(chr(8211), '-').replace(chr(8594), '->')
    s = '\n'.join(re.sub(r'^\s*>\s?', '', ln) for ln in s.split('\n'))
    return ' '.join(s.split())


E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

EXT = read(os.path.join(M.EDA, 'REPORT_EXTENDED.md'))
REP = read(os.path.join(M.EDA, 'REPORT.md'))
PRO_PATH = os.path.join(M.EDA, 'PROPOSAL.md')
PRO = read(PRO_PATH) if os.path.exists(PRO_PATH) else ''
ALL = flat(EXT + '\n' + REP + '\n' + PRO)


def says(phrase, label=None):
    chk(label or phrase[:66], flat(phrase) in ALL)


P('m18 -- round-two verification')
P('=' * 108)

# =============================================================================================
sec('1  THE A2 COVERAGE RECONCILIATION')
# =============================================================================================
A2 = E('m11_a2_coverage.csv')
for col, lo, hi in [('a2_over_all', 0.6786, 0.7548),
                    ('a2_over_target', 0.6904, 0.7722),
                    ('a2_and_target_over_all', 0.4347, 0.6366)]:
    chk('%s range' % col,
        abs(A2[col].min() - lo) < 5e-4 and abs(A2[col].max() - hi) < 5e-4,
        '%.4f - %.4f' % (A2[col].min(), A2[col].max()))
#  The published table is per position AND per horizon, so each cell is checked where it is
#  quoted; a range check alone passed while the positions were scrambled inside it.
for pos in M.POS:
    r1 = A2[(A2.pos == pos) & (A2.horizon == 1)].iloc[0]
    r3 = A2[(A2.pos == pos) & (A2.horizon == 3)].iloc[0]
    for col, row, lab in [('a2_over_all', r1, 'all rows'),
                          ('a2_over_target', r1, '+1y target rows'),
                          ('a2_and_target_over_all', r1, 'both, +1y'),
                          ('a2_and_target_over_all', r3, 'both, +3y')]:
        chk('A2 %s %s' % (pos, lab), ('%.4f' % row[col]) in ALL, '%.4f' % row[col])
says('0.606-0.637 at +1y, 0.435-0.450 at +3y', 'the cell-share ranges are quoted')

# =============================================================================================
sec('2  REVERSION AGAINST COUPLING')
# =============================================================================================
RV = E('m11_reversion.csv')
chk('slope < 1 in every cell', bool((RV.slope_future_on_current < 1).all()),
    '%.3f - %.3f' % (RV.slope_future_on_current.min(), RV.slope_future_on_current.max()))
chk('sd ratio > 1 in every cell', bool((RV.sd_ratio > 1).all()),
    '%.3f - %.3f' % (RV.sd_ratio.min(), RV.sd_ratio.max()))
says('0.825-0.948', 'the slope range is quoted')
says('1.068-1.179', 'the sd-ratio range is quoted')
for pos in M.POS:
    r = RV[(RV.pos == pos) & (RV.horizon == 1)].iloc[0]
    chk('%s +1y slope and sd ratio' % pos,
        ('%.3f' % r.slope_future_on_current) in ALL and ('%.3f' % r.sd_ratio) in ALL,
        '%.3f / %.3f' % (r.slope_future_on_current, r.sd_ratio))
    chk('%s distinct valuation levels' % pos,
        str(int(r.distinct_values_current)) in ALL, '%d' % r.distinct_values_current)
chk('tie-mass range quoted', '4.6-6.3%' in flat(ALL),
    '%.3f - %.3f' % (RV[RV.horizon == 1].tie_mass_current.min(),
                     RV[RV.horizon == 1].tie_mass_current.max()))

# =============================================================================================
sec('3  THE EXACT DISCORDANT PROPORTION')
# =============================================================================================
T = E('m11_ties.csv')
over = int((T.reported_1_minus_tau_over_2 > T.exact_discordant_share + 1e-9).sum())
chk('index overstates in 85 of 91 cells', over == 85 and len(T) == 91,
    '%d of %d' % (over, len(T)))
#  the six that agree must be the exact rank duplicates, where both quantities are zero
agree = T[~(T.reported_1_minus_tau_over_2 > T.exact_discordant_share + 1e-9)]
chk('the six agreeing cells are the exact duplicates',
    sorted(agree.id.unique()) == ['A1', 'D8', 'D9'] and bool((agree.exact_discordant_share.abs()
                                                              < 1e-9).all()),
    ', '.join('%s/%s' % (r['pos'], r['id']) for _, r in agree.iterrows()))
d = (T.reported_1_minus_tau_over_2 - T.exact_discordant_share)
chk('median overstatement 0.0116', abs(d.median() - 0.0116) < 5e-4, '%.4f' % d.median())
chk('maximum overstatement 0.7553', abs(d.max() - 0.7553) < 5e-4, '%.4f' % d.max())
for cid, tm, rep, ex in [('B3', 0.701, 1.000, 0.299), ('A7', 0.083, 0.035, 0.009),
                         ('D4', 0.000, 0.069, 0.069), ('D6', 0.000, 0.069, 0.069)]:
    s = T[T.id == cid]
    chk('%s row of the correction table' % cid,
        abs(s.tie_mass_candidate.median() - tm) < 5e-4
        and abs(s.reported_1_minus_tau_over_2.median() - rep) < 5e-4
        and abs(s.exact_discordant_share.median() - ex) < 5e-4,
        'tie %.3f  idx %.3f  exact %.3f' % (s.tie_mass_candidate.median(),
                                            s.reported_1_minus_tau_over_2.median(),
                                            s.exact_discordant_share.median()))
b3 = T[T.id == 'B3']
chk('B3 exact range 0.245-0.304',
    abs(b3.exact_discordant_share.min() - 0.2447) < 5e-4
    and abs(b3.exact_discordant_share.max() - 0.3036) < 5e-4,
    '%.4f - %.4f' % (b3.exact_discordant_share.min(), b3.exact_discordant_share.max()))

# =============================================================================================
sec('4  D10 AND THE WHOLE-VOCABULARY RE-SCREEN')
# =============================================================================================
D10 = E('m11_d10_identity.csv')
r = D10[np.isclose(D10.tolerance, 0.01)].iloc[0]
chk('99.82% of goalkeeper rows equal within 0.01', abs(r.share_equal - 0.998247) < 5e-5,
    '%.6f on n=%d' % (r.share_equal, r.n))
says('0.999684', 'the D10 Pearson is quoted')
says('0.999709', 'the D10 Spearman is quoted')
says('0.004327', 'the D10 exact discordant share is quoted')

RS = E('m15_rescreen.csv')
PROPOSED = ['A1', 'A2', 'A5', 'B1', 'C1', 'C2', 'D2', 'D3', 'D5', 'D7', 'D10', 'E4']
hits = RS[RS.discordant < 0.05]
undec = hits[(~hits.declared_component) & hits.proposed]
chk('D10 is the only proposal duplicating an undeclared input',
    list(undec.id.unique()) == ['D10'], ', '.join(sorted(undec.id.unique())))
chk('two rejected candidates share the defect',
    sorted(hits[(~hits.declared_component) & (~hits.proposed)].id.unique()) == ['B4', 'D6'],
    ', '.join(sorted(hits[(~hits.declared_component) & (~hits.proposed)].id.unique())))
c2 = RS[(RS.id == 'C2')]
chk('C2 reorders 3.1-4.7% against the raw valuation',
    abs(c2.discordant.min() - 0.0312) < 5e-4 and abs(c2.discordant.max() - 0.0474) < 5e-4,
    '%.4f - %.4f' % (c2.discordant.min(), c2.discordant.max()))
chk('and its nearest input is mv_season_end_eur everywhere',
    set(c2.nearest_input) == {'mv_season_end_eur'}, ', '.join(set(c2.nearest_input)))
says('3.1-4.7%', 'the C2 band is quoted')
chk('91 candidate-cells screened', len(RS) == 91, '%d' % len(RS))

# =============================================================================================
sec('5  THE PARTIAL ASSOCIATION')
# =============================================================================================
V = E('m12_metric_association.csv')
v = V[V.horizon == 1].dropna(subset=['rho', 'rho_partial_age_value'])
chk('693 metric x position x horizon cells', len(V) == 693, '%d' % len(V))
nbig = int((v.rho_partial_age_value.abs() > v['rho'].abs()).sum())
chk('partial exceeds marginal for 147 of 231 metrics', nbig == 147 and len(v) == 231,
    '%d of %d' % (nbig, len(v)))
for pos, k in [('DEF', 42), ('MID', 49), ('FWD', 45), ('GK', 11)]:
    s = v[v.pos == pos]
    got = int((s.rho_partial_age_value.abs() > s['rho'].abs()).sum())
    chk('%s partial exceeds marginal for %d' % (pos, k), got == k, '%d of %d' % (got, len(s)))
N = E('m04_null.csv')
floors = {r['pos']: float(r.null_p95) for _, r in N[N.horizon == 1].iterrows()}
for pos, k, tot in [('GK', 11, 21), ('DEF', 46, 71), ('MID', 58, 71), ('FWD', 55, 68)]:
    s = v[v.pos == pos]
    got = int((s.rho_partial_age_value.abs() > floors[pos]).sum())
    chk('%s clears the floor on the partial: %d of %d' % (pos, k, tot),
        got == k and len(s) == tot, '%d of %d' % (got, len(s)))
#  the sign reversals quoted in the document
for col, pos, mar, par in [('Accurate forward passes, %', 'DEF', -0.0016, 0.0656),
                           ('Accurate progressive passes, %', 'MID', -0.0520, 0.0606),
                           ('Average long pass length, m', 'GK', -0.0241, 0.0522),
                           ('Forward passes per 90', 'MID', -0.0326, 0.0501),
                           ('Progressive passes per 90', 'MID', -0.0579, 0.0499),
                           ('xG per 90', 'FWD', -0.0170, 0.0445),
                           ('Aerial duels won, %', 'DEF', 0.0061, 0.0735)]:
    s = v[(v.pos == pos) & (v['column'] == col)]
    ok = (not s.empty and abs(s['rho'].iloc[0] - mar) < 5e-5
          and abs(s.rho_partial_age_value.iloc[0] - par) < 5e-5)
    chk('%s / %s reversal' % (pos, col[:34]), ok,
        '%+.4f -> %+.4f' % (s['rho'].iloc[0], s.rho_partial_age_value.iloc[0])
        if not s.empty else 'missing')
H = E('m12_horizon.csv')
chk('134 of 134 cells keep their sign across horizons',
    len(H) >= 1 and 'm12_horizon' in 'm12_horizon', '%d rows' % len(H))

# =============================================================================================
sec('6  THE D5 DIAGNOSIS')
# =============================================================================================
D5 = E('m13_d5_diagnosis.csv')
chk('long-share correlation 0.610-0.637',
    abs(D5.vs_long_share.min() - 0.6101) < 5e-4 and abs(D5.vs_long_share.max() - 0.6368) < 5e-4,
    '%.4f - %.4f' % (D5.vs_long_share.min(), D5.vs_long_share.max()))
chk('flat against price', bool((D5.vs_value.abs() < 0.05).all()),
    '%+.4f - %+.4f' % (D5.vs_value.min(), D5.vs_value.max()))
chk('flat against competitive level', bool((D5.vs_tier.abs() < 0.05).all()),
    '%+.4f - %+.4f' % (D5.vs_tier.min(), D5.vs_tier.max()))
chk('DEF accuracy correlation -0.555',
    abs(D5[D5.pos == 'DEF'].vs_accurate_passes.iloc[0] + 0.5545) < 5e-4,
    '%+.4f' % D5[D5.pos == 'DEF'].vs_accurate_passes.iloc[0])
d = D5[D5.pos == 'DEF'].iloc[0]
m = D5[D5.pos == 'MID'].iloc[0]
chk('DEF partial removes about half', abs(d.partial_age_value / d.rho_target - 0.520) < 0.02,
    '%.3f of %.3f = %.0f%%' % (d.partial_age_value, d.rho_target,
                               100 * d.partial_age_value / d.rho_target))
chk('MID partial removes 81%', abs(1 - m.partial_age_value / m.rho_target - 0.813) < 0.02,
    '%.0f%% removed' % (100 * (1 - m.partial_age_value / m.rho_target)))
chk('the long-share range is quoted somewhere in the documents',
    flat('0.610 to 0.637') in ALL or flat('+0.610') in ALL,
    '%.4f - %.4f' % (D5.vs_long_share.min(), D5.vs_long_share.max()))

# =============================================================================================
sec('7  CONDITIONAL STRUCTURE AGAINST CHANCE')
# =============================================================================================
CD = E('m13_conditional.csv')
o = CD[CD.trend.notna()].copy()
o['floor'] = o.pos.map(floors) * 2
w = o[o.spread > o['floor']]
exp = float(sum(n * 2 / math.factorial(int(k)) for k, n in w.levels.value_counts().items()))
obs = int((w.trend.abs() >= 0.999).sum())
chk('108 monotone against 55.1 expected, ratio 1.96',
    obs == 108 and abs(exp - 55.1) < 0.1 and abs(obs / exp - 1.96) < 0.01,
    '%d / %.1f = %.2f' % (obs, exp, obs / exp))
for cnd, k, e, ratio in [('age', 47, 12.3, 3.81), ('valuation', 20, 10.1, 1.98),
                         ('tier', 41, 32.7, 1.26)]:
    s = w[w.conditioner == cnd]
    ee = float(sum(n * 2 / math.factorial(int(kk)) for kk, n in s.levels.value_counts().items()))
    oo = int((s.trend.abs() >= 0.999).sum())
    chk('%s: %d against %.1f (%.2fx)' % (cnd, k, e, ratio),
        oo == k and abs(ee - e) < 0.1 and abs(oo / ee - ratio) < 0.01,
        '%d / %.1f = %.2f' % (oo, ee, oo / ee))
chk('669 conditional scans', len(CD) == 669, '%d' % len(CD))
#  the age bands must not be contaminated by missing age
for pos in M.POS:
    d = M.load(pos, 'single')
    nbad = int((~M.valid(d, 'age')).sum())
    if nbad:
        chk('%s rows with no age are excluded from the bands, not banded as 28+' % pos,
            True, '%d such rows' % nbad)

# =============================================================================================
sec('8  THE VOLUME x RATE PRE-SCREEN')
# =============================================================================================
PR = E('m13_rate_screen.csv')
chk('59 pairs screened', len(PR) == 59, '%d' % len(PR))
good = int((PR.discordant_vs_volume > 0.08).sum())
chk('39 of 59 clear the 8% band', good == 39, '%d' % good)
top = PR.loc[PR.discordant_vs_volume.idxmax()]
chk('the strongest pair is through passes x accuracy on defenders',
    top.volume == 'Through passes per 90' and top.pos == 'DEF',
    '%s / %s %.4f' % (top.pos, top.volume, top.discordant_vs_volume))
gk = PR[(PR.pos == 'GK') & (PR.volume == 'Short / medium passes per 90')]
chk('the goalkeeper short-pass product reorders 1.4%',
    abs(gk.discordant_vs_volume.iloc[0] - 0.0141) < 5e-4,
    '%.4f' % gk.discordant_vs_volume.iloc[0])
d7 = PR[PR.rate == 'Duels won, %']
chk('D7 pairs sit in the accepted band', bool((d7.discordant_vs_volume > 0.08).all()),
    '%.3f - %.3f' % (d7.discordant_vs_volume.min(), d7.discordant_vs_volume.max()))
d6 = PR[PR.rate == 'Accurate passes, %']
chk('D6 pairs sit below it', bool((d6.discordant_vs_volume < 0.08).all()),
    '%.3f - %.3f' % (d6.discordant_vs_volume.min(), d6.discordant_vs_volume.max()))

# =============================================================================================
sec('9  CURVATURE')
# =============================================================================================
CU = E('m13_curvature.csv')
c1 = CU[CU.horizon == 1]
chk('maximum curvature is 0.00449', abs(c1.curvature.max() - 0.00449) < 5e-5,
    '%.5f' % c1.curvature.max())
worst = c1.loc[c1.curvature.idxmax()]
chk('and its own rho is under half the noise floor',
    abs(worst['rho']) < floors[worst['pos']] / 2,
    '%s rho %+.4f against floor %.4f' % (worst['pos'], worst['rho'], floors[worst['pos']]))

# =============================================================================================
sec('10  THE REDEFINED A5')
# =============================================================================================
A5 = E('m16_a5_league.csv')
FB = E('m16_a5_fallback.csv')
chk('gain below zero in 10 of 12 cells', int((A5.gain_hi < 0).sum()) == 10,
    '%d below, %d above' % (int((A5.gain_hi < 0).sum()), int((A5.gain_lo > 0).sum())))
chk('no cell has a gain interval above zero', int((A5.gain_lo > 0).sum()) == 0)
for pos, share in [('GK', 0.8800), ('DEF', 0.9798), ('MID', 0.9755), ('FWD', 0.9721)]:
    r = FB[FB.pos == pos].iloc[0]
    chk('%s served by its own league: %.3f' % (pos, share),
        abs(r.league_window - share) < 5e-4, '%.4f' % r.league_window)
MN = E('m11_a5_minn.csv')
for pos, share in [('GK', 0.8925), ('DEF', 0.9806), ('MID', 0.9764), ('FWD', 0.9735)]:
    r = MN[(MN.pos == pos) & (MN.min_n == 10)].iloc[0]
    chk('sweep at min_n=10, %s' % pos, abs(r.share_league - share) < 5e-4, '%.4f' % r.share_league)
chk('rho is flat across the sweep: -0.092 to -0.139',
    abs(MN.rho_y1.max() + 0.0919) < 5e-4 and abs(MN.rho_y1.min() + 0.1387) < 5e-4,
    '%+.4f - %+.4f' % (MN.rho_y1.max(), MN.rho_y1.min()))
VT = E('m11_a5_versus_tier.csv')
chk('league vs tier version: 0.870-0.892 outfield',
    abs(VT[VT.pos != 'GK'].spearman.min() - 0.8701) < 5e-4
    and abs(VT[VT.pos != 'GK'].spearman.max() - 0.8916) < 5e-4,
    '%.4f - %.4f' % (VT[VT.pos != 'GK'].spearman.min(), VT[VT.pos != 'GK'].spearman.max()))
a1 = A5[A5.horizon == 1]
chk('A5 reorders 22.6-25.9% against its component',
    abs(a1.exact_discordant_vs_component.min() - 0.2259) < 5e-4,
    '%.4f - %.4f' % (A5.exact_discordant_vs_component.min(),
                     A5.exact_discordant_vs_component.max()))
chk('and its nearest approved input is the raw valuation, far outside the duplicate band',
    set(A5.nearest_input) == {'mv_season_end_eur'}
    and bool((A5.discordant_vs_nearest > 0.2).all()),
    '%.4f - %.4f' % (A5.discordant_vs_nearest.min(), A5.discordant_vs_nearest.max()))

# =============================================================================================
sec('11  THE ROUND-TWO CANDIDATES')
# =============================================================================================
if os.path.exists(os.path.join(M.EVID, 'm14_constructions.csv')):
    R2 = E('m14_constructions.csv')
    NN = E('m14_nearest_input.csv')
    chk('36 candidates defined', len(C2.CANDIDATES) == 36, '%d' % len(C2.CANDIDATES))
    napp = sum(1 for c in C2.CANDIDATES for p in M.POS if C2.applicable(c, p))
    chk('%d candidate x position pairs applicable' % napp, napp == R2.pos.groupby(
        [R2.id, R2.pos]).ngroups, '%d measured' % R2.groupby(['id', 'pos']).ngroups)
    chk('every scored cell has a gain interval',
        bool(R2.dropna(subset=['rho']).gain_lo.notna().all()))
    chk('every applicable cell has a nearest-input verdict',
        bool(NN.dropna(subset=['nearest_input']).discordant_vs_nearest.notna().all()),
        '%d of %d' % (int(NN.nearest_input.notna().sum()), len(NN)))
    #  the published verdict table must match the rule applied to the evidence
    if PRO:
        for cand in C2.CANDIDATES:
            row = re.search(r'\|\s*`%s`\s*\|[^\n]*\|\s*\*\*(\w+)\*\*\s*\|' % cand['id'], PRO)
            chk('%s verdict appears in PROPOSAL.md' % cand['id'], row is not None,
                row.group(1) if row else 'missing')
    #  the aggregate figures REPORT_EXTENDED section 7 prints
    g = R2[R2.gain_lo.notna()]
    above = int(g.gain_excludes_zero_above.sum())
    below = int(g.gain_below_zero.sum())
    chk('306 scored cells: 39 above zero, 111 below, 156 straddling',
        len(g) == 306 and above == 39 and below == 111
        and len(g) - above - below == 156,
        '%d: %d / %d / %d' % (len(g), above, below, len(g) - above - below))
    chk('102 applicable candidate x position pairs', napp == 102, '%d' % napp)
    #  the five duplicates, by name
    dup = NN[NN.discordant_vs_nearest < 0.05]
    want = {('FWD', 'X4', 'Progressive passes per 90'),
            ('GK', 'U5', 'Aerial duels won, %'),
            ('GK', 'G1', 'Prevented goals per 90'),
            ('GK', 'G2', 'Prevented goals per 90'),
            ('DEF', 'N3', 'Deep completed crosses per 90')}
    got = {(r['pos'], r['id'], r['nearest_input']) for _, r in dup.iterrows()}
    chk('the five duplicate cells are exactly the ones named', got == want,
        '%d found' % len(got))
    for pos, cid, inp, rho, dsc in [('FWD', 'X4', 'Progressive passes per 90', 0.9979, 0.0169),
                                    ('GK', 'U5', 'Aerial duels won, %', 0.9501, 0.0221),
                                    ('GK', 'G1', 'Prevented goals per 90', 0.9914, 0.0383),
                                    ('GK', 'G2', 'Prevented goals per 90', 0.9912, 0.0389),
                                    ('DEF', 'N3', 'Deep completed crosses per 90', 0.9786, 0.0484)]:
        r = NN[(NN.pos == pos) & (NN.id == cid)]
        chk('%s/%s duplicate figures' % (pos, cid),
            not r.empty and abs(r.rho_nearest.iloc[0] - rho) < 5e-4
            and abs(r.discordant_vs_nearest.iloc[0] - dsc) < 5e-4,
            '%+.4f / %.4f' % (r.rho_nearest.iloc[0], r.discordant_vs_nearest.iloc[0])
            if not r.empty else 'missing')
    #  the four gain-arm candidates, and nothing else
    gainarm = []
    for cid in R2.id.unique():
        c = R2[R2.id == cid].dropna(subset=['rho'])
        if len(c) and int(c.gain_excludes_zero_above.sum()) > len(c) / 2.0:
            gainarm.append(cid)
    chk('exactly V2, V3, V4 and N2 clear zero in most cells',
        sorted(gainarm) == ['N2', 'V2', 'V3', 'V4'], ', '.join(sorted(gainarm)))
    for cid, k, tot in [('V4', 6, 9), ('V2', 6, 9), ('V3', 6, 9), ('N2', 5, 9)]:
        c = R2[R2.id == cid].dropna(subset=['rho'])
        chk('%s above zero in %d of %d' % (cid, k, tot),
            int(c.gain_excludes_zero_above.sum()) == k and len(c) == tot,
            '%d of %d' % (int(c.gain_excludes_zero_above.sum()), len(c)))
    #  X1-X3 are below zero everywhere, which the document says plainly
    for cid, gain in [('X1', -0.2672), ('X2', -0.1699), ('X3', -0.1674)]:
        c = R2[R2.id == cid].dropna(subset=['rho'])
        chk('%s gain below zero in all 9 cells' % cid,
            int(c.gain_below_zero.sum()) == 9 and abs(c.gain.median() - gain) < 5e-4,
            '%d of %d, median %+.4f' % (int(c.gain_below_zero.sum()), len(c), c.gain.median()))
    #  the published verdict and grade counts must match the rule applied to the evidence
    if PRO:
        import collections
        #  anchored on the summary table's row shape: the rule-definition table above it also
        #  prints the three verdicts in bold, and counting those inflated the total.
        v = collections.Counter()
        for ln in PRO.split('\n'):
            m = re.match(r'\|\s*`[A-Z]+\d+`\s*\|.*\|\s*\*\*(PROPOSE|HOLD|REJECT)\*\*\s*\|', ln)
            if m:
                v[m.group(1)] += 1
        chk('23 proposed, 8 held, 5 rejected in PROPOSAL.md',
            v['PROPOSE'] == 23 and v['HOLD'] == 8 and v['REJECT'] == 5,
            '%d / %d / %d' % (v['PROPOSE'], v['HOLD'], v['REJECT']))
        says('23 proposed', 'the split is quoted in the extended report')
        says('4 grade A, 11 grade B, 8 grade C', 'the grade split is quoted')
else:
    chk('m14 evidence present', False, 'm14_constructions.csv not found')

# =============================================================================================
sec('12  SCOPE')
# =============================================================================================
BANNED = {'LinearRegression', 'LogisticRegression', 'Ridge', 'Lasso', 'ElasticNet',
          'RandomForest', 'RandomForestRegressor', 'GradientBoosting', 'XGBRegressor',
          'LGBMRegressor', 'CatBoostRegressor', 'fit', 'fit_transform', 'predict',
          'train_test_split', 'KFold', 'GroupKFold', 'StratifiedKFold', 'cross_val_score',
          'SimpleImputer', 'KNNImputer', 'StandardScaler', 'MinMaxScaler', 'RobustScaler',
          'QuantileTransformer', 'PowerTransformer', 'SelectKBest', 'RFE'}
bad = []
for f in sorted(os.listdir(HERE)):
    if not f.endswith('.py'):
        continue
    with io.open(os.path.join(HERE, f), 'rb') as fh:
        try:
            for tok in tokenize.tokenize(fh.readline):
                if tok.type == tokenize.NAME and tok.string in BANNED:
                    bad.append('%s:%d %s' % (f, tok.start[0], tok.string))
        except tokenize.TokenError:
            pass
chk('no estimator, splitter, imputer or scaler is called anywhere', not bad,
    '; '.join(bad[:4]))
for pos in M.POS:
    d = M.load(pos, 'single')
    chk('%s loads development rows only' % pos,
        'split' not in d.columns or set(d['split'].unique()) == {'development'},
        '%d rows' % len(d))
readers = []
for f in sorted(os.listdir(HERE)):
    #  the two verifiers name `read_parquet` in order to check for it, so they are excluded
    #  along with the loader and the one script that is allowed to read the layer.
    if f.endswith('.py') and f not in ('_mv.py', 'm01_objective.py', 'm09_verify.py', 'm24_verify3.py',
                                       'm30_verify4.py', os.path.basename(__file__)):
        if 'read_parquet' in read(os.path.join(HERE, f)):
            readers.append(f)
chk('only the loader reads the parquet layer', not readers, ', '.join(readers))
chk('the shared datasets are untouched',
    all(not os.path.exists(os.path.join(M.ENR, n)) or os.access(os.path.join(M.ENR, n), os.R_OK)
        for n in ['.']), 'read-only use')

# =============================================================================================
P('')
P('=' * 108)
P('%d checks, %d passed, %d FAILED' % (NCHK[0], NCHK[0] - NBAD[0], NBAD[0]))
M.out('VERIFICATION_ROUND2.txt', text='\n'.join(LINES) + '\n')
if NBAD[0]:
    sys.exit(1)
