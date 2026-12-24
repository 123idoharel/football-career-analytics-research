# -*- coding: utf-8 -*-
"""
d01 -- the approved inputs, targets and transfer-observation structure, measured.

Establishes what there is to work with before anything is proposed:
    1  candidate inputs per position, professional and non-professional
    2  the target set and its coverage
    3  the target <-> source-metric pairing that defines the objective
    4  coverage of every candidate input (the height / foot / mv caveats, measured)
    5  the source and destination competitive environments
    6  transfer-linkage structure

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d01')
L('d01 -- destination performance: inputs, targets and transfer structure')
L('=' * 100)
L('')
L('One row is one observed club-to-club transfer. Prediction cutoff: transfer_cutoff.')
L('Development rows only; the test split is not read.')
L('')

#  ---------------------------------------------------------------------------------------- 1
L('1. CANDIDATE INPUTS (single-season)')
L('')
rows = []
for pos in D.POS:
    pi, mt = D.inputs(pos), D.metrics(pos)
    npro = [c for c in pi if c in D.NONPRO]
    rows.append(dict(pos=pos, candidates=len(pi), professional=len(mt),
                     non_professional=len(npro),
                     targets=len(D.targets(pos)), prohibited=len(D.prohibited(pos))))
INV = pd.DataFrame(rows)
L(INV.to_string(index=False))
L('')
L('The 15 non-professional inputs are identical across positions:')
L('   ' + ', '.join(D.NONPRO))
L('')
L('   `tier_d` and `club_tier_d` are the KNOWN DESTINATION ENVIRONMENT -- the division and the')
L('   club are known the day the move happens, which is what separates them from the destination')
L('   outcome columns. They are candidate inputs as of specification v3.1.')
L('')

#  ---------------------------------------------------------------------------------------- 2,3
L('2. TARGETS AND THE SOURCE-METRIC PAIRING')
L('')
L('   EVERY target is the destination-season value of a metric that also exists, under exactly')
L('   the same name, as a source-side input. Asserted in `_dp.pairs`, not assumed.')
L('')
tg = []
for pos in D.POS:
    d = D.load(pos, columns=None)
    for t, base in D.pairs(pos):
        yv, xv = D.num(d[t]), D.num(d[base])
        r, n = D.spearman(xv, yv)
        tg.append(dict(pos=pos, target=t[2:],
                       y_cover=float(np.isfinite(yv).mean()),
                       src_cover=float(np.isfinite(xv).mean()),
                       y_median=float(np.nanmedian(yv)),
                       src_median=float(np.nanmedian(xv)),
                       rho_src_to_target=r, n=n))
    D.unload(pos)
TG = pd.DataFrame(tg)
TG.to_csv(D.out('d01_targets.csv'), index=False, encoding='utf-8')
for pos in D.POS:
    s = TG[TG['pos'] == pos]
    L('   %s -- %d targets' % (pos, len(s)))
    L(s[['target', 'y_cover', 'src_cover', 'src_median', 'y_median',
         'rho_src_to_target', 'n']].to_string(index=False, float_format=lambda v: '%.4f' % v))
    L('')
L('   The last column is the SAME-METRIC PERSISTENCE: Spearman between the source value of a')
L('   metric and its destination value. It is the dominant relationship in this objective and')
L('   the reference every proposed feature has to be judged against.')
L('')
L('   persistence across all %d (position, target) pairs:  median %.4f   min %.4f   max %.4f'
  % (len(TG), TG.rho_src_to_target.median(), TG.rho_src_to_target.min(),
     TG.rho_src_to_target.max()))
L('')

#  ---------------------------------------------------------------------------------------- 4
L('3. COVERAGE OF EVERY CANDIDATE INPUT')
L('')
cov = []
for pos in D.POS:
    d = D.load(pos)
    for c in D.inputs(pos):
        m = D.valid(d, c)
        cov.append(dict(pos=pos, column=c, kind=('non-professional' if c in D.NONPRO
                                                 else 'professional'),
                        coverage=float(m.mean()), n_valid=int(m.sum()), rows=len(d)))
    D.unload(pos)
COV = pd.DataFrame(cov)
COV.to_csv(D.out('d01_coverage.csv'), index=False, encoding='utf-8')
L('   professional metrics, coverage distribution by position')
L(COV[COV.kind == 'professional'].groupby('pos').coverage.describe()
  [['min', '25%', '50%', '75%', 'max']].to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   non-professional inputs, coverage')
piv = COV[COV.kind == 'non-professional'].pivot_table(index='column', columns='pos',
                                                      values='coverage')
L(piv[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   NOTE  `height` and `foot` are read with 0 / empty treated as MISSING, which is what the')
L('   raw layer states they mean. The coverage above is therefore the honest figure, not the')
L('   non-null rate.')
L('')
low = COV[(COV.kind == 'professional') & (COV.coverage < 0.5)]
L('   professional metrics below 0.50 coverage: %d of %d cells'
  % (len(low), int((COV.kind == 'professional').sum())))
if len(low):
    L(low.groupby('pos').size().to_string())
    L('   the ten thinnest:')
    L(low.nsmallest(10, 'coverage')[['pos', 'column', 'coverage']].to_string(
        index=False, float_format=lambda v: '%.4f' % v))
L('')

#  ---------------------------------------------------------------------------------------------
L('4. THE TWO COMPETITIVE ENVIRONMENTS')
L('')
env = []
for pos in D.POS:
    d = D.load(pos)
    ts, td = D.num(d['tier_s']) if 'tier_s' in d.columns else D.num(d['tier']), D.num(d['tier_d'])
    cs = D.num(d['club_tier']) if 'club_tier' in d.columns else np.full(len(d), np.nan)
    cd = D.num(d['club_tier_d'])
    env.append(dict(
        pos=pos, rows=len(d),
        tier_s_median=np.nanmedian(ts), tier_d_median=np.nanmedian(td),
        same_tier=float(np.nanmean(ts == td)),
        moves_up=float(np.nanmean(td < ts)), moves_down=float(np.nanmean(td > ts)),
        rho_tier_s_d=D.spearman(ts, td)[0],
        club_tier_cover=float(np.isfinite(cs).mean()),
        club_tier_d_cover=float(np.isfinite(cd).mean()),
        rho_club_tier_s_d=D.spearman(cs, cd)[0]))
    D.unload(pos)
ENV = pd.DataFrame(env)
ENV.to_csv(D.out('d01_environment.csv'), index=False, encoding='utf-8')
L(ENV.to_string(index=False, float_format=lambda v: '%.4f' % v))
L('')
L('   League tier is 1-8 (1 strongest). `moves_up` is tier_d < tier_s.')
L('   Club tier is 1-4 within the competition-season (1 strongest).')
L('')

#  ---------------------------------------------------------------------------------------------
L('5. TRANSFER LINKAGE')
L('')
lk = []
for pos in D.POS:
    d = D.load(pos)
    r = dict(pos=pos, rows=len(d))
    for c in ('gap', 'start_gap_days'):
        if c in d.columns:
            v = D.num(d[c])
            r[c + '_median'] = np.nanmedian(v)
    for c in ('same_period', 'cross_calendar', 'is_return', 'same_club_family',
              'internal_club_move', 'arrival_dated'):
        if c in d.columns:
            r[c] = float(pd.Series(d[c]).astype('boolean').mean())
    lk.append(r)
    D.unload(pos)
LK = pd.DataFrame(lk)
LK.to_csv(D.out('d01_linkage.csv'), index=False, encoding='utf-8')
L(LK.to_string(index=False, float_format=lambda v: '%.4f' % v))
L('')
for pos in D.POS:
    d = D.load(pos)
    for c in ('transfer_evidence', 'stratum', 'club_level_d', 'fmt_d'):
        if c in d.columns:
            vc = d[c].astype(str).value_counts(normalize=True)
            L('   %-4s %-18s %s' % (pos, c, dict(vc.head(4).round(4))))
    D.unload(pos)
    L('')

L('=' * 100)
L('d01 complete. %d targets over 4 positions; every one paired to a source-side metric.'
  % len(TG))
L.save()
print('')
print('wrote out/d01_{targets,coverage,environment,linkage}.csv and _d01.log')
