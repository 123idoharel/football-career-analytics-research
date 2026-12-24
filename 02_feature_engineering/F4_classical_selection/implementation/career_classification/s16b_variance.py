# -*- coding: utf-8 -*-
"""
s16b -- testing the variance-allocation explanation for low professional-development retention.

DIAGNOSTIC ONLY. Nothing here changes the methodology; the player-averaged statistics below are a
TEST of an explanation, not a proposed representation.

The explanation to test: in version A a player's class is constant across his history-depth rows,
so every bit of a feature's WITHIN-player variance is by construction within-class error. eta^2 is
SS_between_class / SS_total, so a feature that places much of its variance within player has a
mechanically lower ceiling regardless of how well its between-player part tracks the target.

Professional-development features place 45.0% of their variance within player, against 22.2% for
raw current-season metrics (s16). The prediction is therefore specific and falsifiable: collapsing
each feature to its player mean should raise professional-development association by MORE than it
raises raw-metric association. If it does not, the explanation is wrong.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

ECON_CURRENT = ['mv_end_eur', 'mv_start_eur']
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


def block6(col, blk, grp):
    blk, grp = str(blk), str(grp)
    if blk.startswith('historical'):
        b = blk.split()[-1]
        return {'A': 'economic development', 'B': 'professional development'}.get(
            b, 'other historical')
    if grp == 'raw performance':
        return 'raw professional'
    if grp == 'engineered':
        return 'engineered current'
    if col in ECON_CURRENT:
        return 'economic information'
    return 'other current context'


rows = []
for v in C.VERS:
    for p in C.POS:
        key = C.tag(v, p, 'multi')
        S = C.dataset_stats(v, p, 'multi', 0, 0)
        d, y, pid, X = S['d'], S['y'], S['pid'], S['X']
        ok, _ = C.contrast_support(d)
        reg = C.registry(v, p, 'multi')
        blk = dict(zip(reg.column, reg.block.fillna('')))
        grp = dict(zip(reg.column, reg.group.fillna('')))

        # player-collapsed panel: one row per player, feature and label averaged
        ser = pd.Series(pid)
        ymean = pd.Series(y).groupby(ser).mean().values
        yfirst = pd.Series(y).groupby(ser).first().values
        order = pd.Series(y).groupby(ser).mean().index.values
        pid_c = order
        okc, _ = C.contrast_support(pd.DataFrame(dict(
            final_class=pd.Series(yfirst).map({0: 'Regular', 1: 'Elite', 2: 'Superstar'}),
            pid=pid_c)))

        for i, c in enumerate(S['used']):
            st = S['obs'][i]
            xc = pd.Series(X[c]).groupby(ser).mean().values
            stc = C.feature_stats(xc, yfirst, pid_c, okc)
            dv = [abs(t) for t in st[2:] if np.isfinite(t)]
            dvc = [abs(t) for t in (stc[2:] if stc else []) if np.isfinite(t)]
            rows.append(dict(
                dataset=key, version=v, pos=p, feature=c,
                block6=block6(c, blk.get(c, ''), grp.get(c, '')),
                eta2=st[0], rho=abs(st[1]), cliff=max(dv) if dv else np.nan,
                eta2_c=stc[0] if stc else np.nan,
                rho_c=abs(stc[1]) if stc and np.isfinite(stc[1]) else np.nan,
                cliff_c=max(dvc) if dvc else np.nan,
                selected=C.passes(st)[0],
                selected_c=C.passes(stc)[0] if stc else False))
        print('   %-22s %d features collapsed to %d players' % (key, len(S['used']), len(pid_c)))

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.EV, 's16b_variance.csv'), index=False, encoding='utf-8-sig')

P('=' * 104)
P('s16b -- does the variance-allocation explanation survive its own test?')
P('=' * 104)
P()
P('   Panel statistics against player-collapsed statistics, eight multi-season datasets.')
P('   The collapse removes within-player variance from BOTH the feature and the label.')
P()
P('   %-26s %6s | %9s %9s %7s | %9s %9s %7s'
  % ('block', 'n', 'eta^2', 'eta^2 col', 'ratio', 'sel %', 'sel % col', 'change'))
P('   ' + '-' * 92)
for b, g in T.groupby('block6'):
    e, ec = g.eta2.median(), g.eta2_c.median()
    P('   %-26s %6d | %9.4f %9.4f %7.2f | %8.1f%% %8.1f%% %+6.1f'
      % (b, len(g), e, ec, ec / e if e > 0 else np.nan,
         100 * g.selected.mean(), 100 * g.selected_c.mean(),
         100 * (g.selected_c.mean() - g.selected.mean())))
P()
P('   THE PREDICTION: professional development should gain MORE than raw professional.')
pd_g = T[T.block6 == 'professional development']
rw_g = T[T.block6 == 'raw professional']
rp = pd_g.eta2_c.median() / pd_g.eta2.median()
rr = rw_g.eta2_c.median() / rw_g.eta2.median()
P('      professional development eta^2 ratio  %.2f' % rp)
P('      raw professional         eta^2 ratio  %.2f' % rr)
P('      -> the prediction is %s' % ('CONFIRMED' if rp > rr else 'REFUTED'))
P()
P('   By version (version A has class constant within player, so the mechanism should be')
P('   strongest there):')
P()
P('   %-10s %-26s %9s %9s %7s' % ('version', 'block', 'eta^2', 'eta^2 col', 'ratio'))
P('   ' + '-' * 66)
for v in C.VERS:
    for b in ['professional development', 'raw professional']:
        g = T[(T.version == v) & (T.block6 == b)]
        e, ec = g.eta2.median(), g.eta2_c.median()
        P('   %-10s %-26s %9.4f %9.4f %7.2f' % (v, b, e, ec, ec / e if e > 0 else np.nan))
P()
P('   Professional-development features that the collapse would newly select:')
nw = pd_g[(~pd_g.selected) & (pd_g.selected_c)]
P('      %d of %d currently rejected' % (len(nw), int((~pd_g.selected).sum())))
for _, r in nw.sort_values('eta2_c', ascending=False).head(10).iterrows():
    P('      %-22s %-30s eta^2 %.4f -> %.4f' % (r.dataset, r.feature, r.eta2, r.eta2_c))
P()
P('   NOTE. The collapse is a DIAGNOSTIC, not a proposal. Collapsing the panel would discard the')
P('   history-depth structure that the multi-season representation exists to provide, would change')
P('   the approved populations, and in version B would destroy the within-player label variation')
P('   that distinguishes that version from version A. It is run here only to establish whether the')
P('   variance-allocation explanation predicts the right thing.')

with open(os.path.join(C.EV, 's16b_variance.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s16b_variance.csv, s16b_variance.txt')
