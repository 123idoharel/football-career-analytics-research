# -*- coding: utf-8 -*-
"""
s16 -- why professional historical retention is low, and why forward single-season datasets retain
more than the other positions.

DIAGNOSTIC ONLY. No model is fitted, no threshold is changed, the test split is never read.

The question the brief poses is whether these are genuine differences in measured association or
artefacts of population composition, class distribution or the criterion itself. Each candidate
explanation is therefore measured separately rather than argued.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

LINES = []
ECON_CURRENT = ['mv_end_eur', 'mv_start_eur']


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


def within_share(vals, pid):
    """Share of total variance that sits WITHIN players (0 = all between-player)."""
    m = np.isfinite(vals)
    if m.sum() < 10:
        return np.nan
    x, q = vals[m], pid[m]
    g = pd.Series(x).groupby(pd.Series(q)).transform('mean').values
    tot = np.var(x)
    return float(np.var(x - g) / tot) if tot > 0 else np.nan


POP, STATS = [], []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            S = C.dataset_stats(v, p, s, 0, 0)
            d, y, pid, X = S['d'], S['y'], S['pid'], S['X']
            reg = C.registry(v, p, s)
            blk = dict(zip(reg.column, reg.block.fillna('')))
            grp = dict(zip(reg.column, reg.group.fillna('')))

            npl = {c: d.loc[d.final_class == c, 'pid'].nunique() for c in C.CLS}
            nrw = {c: int((d.final_class == c).sum()) for c in C.CLS}
            vary = d.groupby('pid').final_class.nunique()
            POP.append(dict(
                dataset=key, setting=s, version=v, pos=p, rows=len(d),
                players=d.pid.nunique(), rows_per_player=len(d) / d.pid.nunique(),
                reg_rows=nrw['Regular'], eli_rows=nrw['Elite'], sup_rows=nrw['Superstar'],
                reg_pl=npl['Regular'], eli_pl=npl['Elite'], sup_pl=npl['Superstar'],
                sup_share=100.0 * nrw['Superstar'] / len(d),
                elite_plus=100.0 * (nrw['Elite'] + nrw['Superstar']) / len(d),
                players_multi_class=int((vary > 1).sum()),
                label_within_var=within_share(y, pid)))

            for i, c in enumerate(S['used']):
                st = S['obs'][i]
                dv = [abs(t) for t in st[2:] if np.isfinite(t)]
                STATS.append(dict(
                    dataset=key, setting=s, version=v, pos=p, feature=c,
                    block6=block6(c, blk.get(c, ''), grp.get(c, '')),
                    eta2=st[0], rho=abs(st[1]) if np.isfinite(st[1]) else np.nan,
                    max_cliff=max(dv) if dv else np.nan,
                    d_RE=abs(st[2]) if np.isfinite(st[2]) else np.nan,
                    d_ES=abs(st[3]) if np.isfinite(st[3]) else np.nan,
                    d_RS=abs(st[4]) if np.isfinite(st[4]) else np.nan,
                    feat_within_var=within_share(X[c], pid),
                    selected=C.passes(st)[0], n_criteria=sum(C.passes(st)[1])))

PP = pd.DataFrame(POP)
SS = pd.DataFrame(STATS)
PP.to_csv(os.path.join(C.EV, 's16_population.csv'), index=False, encoding='utf-8-sig')
SS.to_csv(os.path.join(C.EV, 's16_stats.csv'), index=False, encoding='utf-8-sig')

P('=' * 108)
P('s16 -- diagnosing the two retention discrepancies')
P('=' * 108)

P()
P('1. POPULATION COMPOSITION AND CLASS DISTRIBUTION')
P()
P('   %-20s %6s %7s %5s | %6s %5s %5s | %6s %5s %5s | %6s %6s'
  % ('dataset', 'rows', 'players', 'r/p', 'Reg', 'Eli', 'Sup', 'Reg*', 'Eli*', 'Sup*',
     'Sup %', 'E+S %'))
P('   %-20s %6s %7s %5s | %-18s | %-18s | %13s'
  % ('', '', '', '', '      rows', '   distinct players', ''))
P('   ' + '-' * 104)
for _, r in PP.iterrows():
    P('   %-20s %6d %7d %5.2f | %6d %5d %5d | %6d %5d %5d | %5.1f%% %5.1f%%'
      % (r.dataset, r.rows, r.players, r.rows_per_player, r.reg_rows, r.eli_rows, r.sup_rows,
         r.reg_pl, r.eli_pl, r.sup_pl, r.sup_share, r.elite_plus))

P()
P('2. WHY FORWARD SINGLE-SEASON DATASETS RETAIN MORE')
P()
P('   (a) Is the candidate pool the same across positions?')
sets = {}
for v in ['clsA']:
    for p in C.POS:
        sets[p] = set(C.candidates(v, p, 'single'))
P('       GK %d, DEF %d, MID %d, FWD %d candidates.'
  % tuple(len(sets[p]) for p in C.POS))
P('       DEF n MID n FWD shared: %d   DEF-only %d   MID-only %d   FWD-only %d'
  % (len(sets['DEF'] & sets['MID'] & sets['FWD']),
     len(sets['DEF'] - sets['MID'] - sets['FWD']),
     len(sets['MID'] - sets['DEF'] - sets['FWD']),
     len(sets['FWD'] - sets['DEF'] - sets['MID'])))
shared = sets['DEF'] & sets['MID'] & sets['FWD']
P()
P('   (b) Measured association on the SHARED candidates only -- same features, four populations.')
P('       If forwards still lead here, the difference is not the candidate pool.')
P()
SG = SS[(SS.setting == 'single') & (SS.feature.isin(shared))]
P('       %-20s %7s %9s %9s %9s %9s'
  % ('dataset', 'shared', 'med eta^2', 'med |rho|', 'med max|d|', 'pass %'))
P('       ' + '-' * 70)
for key, g in SG.groupby('dataset', sort=False):
    P('       %-20s %7d %9.4f %9.3f %9.3f %8.1f%%'
      % (key, len(g), g.eta2.median(), g.rho.median(), g.max_cliff.median(),
         100 * g.selected.mean()))
P()
P('   (c) Position-specific candidates, same comparison:')
P()
SP = SS[(SS.setting == 'single') & (~SS.feature.isin(shared))]
P('       %-20s %7s %9s %9s %9s %9s'
  % ('dataset', 'specific', 'med eta^2', 'med |rho|', 'med max|d|', 'pass %'))
P('       ' + '-' * 70)
for key, g in SP.groupby('dataset', sort=False):
    if len(g):
        P('       %-20s %7d %9.4f %9.3f %9.3f %8.1f%%'
          % (key, len(g), g.eta2.median(), g.rho.median(), g.max_cliff.median(),
             100 * g.selected.mean()))
P()
P('   (d) Which criterion carries the forward advantage?')
P()
for key, g in SS[SS.setting == 'single'].groupby('dataset', sort=False):
    P('       %-20s eta^2 %5.1f%%   |rho| %5.1f%%   Cliff %5.1f%%   ->  2-of-3 %5.1f%%'
      % (key, 100 * (g.eta2 >= C.ETA2).mean(), 100 * (g.rho >= C.RHO).mean(),
         100 * (g.max_cliff >= C.DELTA).mean(), 100 * g.selected.mean()))

P()
P('3. WHY PROFESSIONAL HISTORICAL (BLOCK B) RETENTION IS LOW')
P()
P('   (a) Measured association by block, multi-season datasets only:')
P()
MB = SS[SS.setting == 'multi']
P('       %-26s %7s %9s %9s %9s %9s'
  % ('block', 'n', 'med eta^2', 'med |rho|', 'med max|d|', 'pass %'))
P('       ' + '-' * 74)
for b, g in MB.groupby('block6'):
    P('       %-26s %7d %9.4f %9.3f %9.3f %8.1f%%'
      % (b, len(g), g.eta2.median(), g.rho.median(), g.max_cliff.median(),
         100 * g.selected.mean()))
P()
P('   (b) Version A against version B on the SAME historical professional features:')
P()
PD = MB[MB.block6 == 'professional development']
P('       %-8s %-20s %9s %9s %9s %9s'
  % ('pos', 'comparison', 'med eta^2', 'med |rho|', 'med max|d|', 'pass %'))
P('       ' + '-' * 72)
for p in C.POS:
    for v in C.VERS:
        g = PD[(PD.pos == p) & (PD.version == v)]
        if len(g):
            P('       %-8s %-20s %9.4f %9.3f %9.3f %8.1f%%'
              % (p, v, g.eta2.median(), g.rho.median(), g.max_cliff.median(),
                 100 * g.selected.mean()))
P()
P('   (c) The label-structure mechanism.')
P()
P('       A historical feature is measured once per history-depth row and varies little within a')
P('       player. If the TARGET varies within player, that part of the label variation cannot be')
P('       explained by a near-constant feature, and every association statistic is attenuated.')
P()
P('       %-20s %10s %12s %14s %14s'
  % ('dataset', 'players', 'multi-class', 'label within %', 'blockB within %'))
P('       ' + '-' * 76)
for _, r in PP[PP.setting == 'multi'].iterrows():
    g = PD[PD.dataset == r.dataset]
    P('       %-20s %10d %12d %13.1f%% %13.1f%%'
      % (r.dataset, r.players, r.players_multi_class, 100 * r.label_within_var,
         100 * g.feat_within_var.median() if len(g) else np.nan))
P()
P('   (d) Which Cliff contrast carries professional development, where it is retained:')
P()
P('       %-20s %10s %10s %10s' % ('dataset', 'Reg->Eli', 'Eli->Sup', 'Reg->Sup'))
P('       ' + '-' * 54)
for key, g in PD.groupby('dataset', sort=False):
    P('       %-20s %10.3f %10.3f %10.3f'
      % (key, g.d_RE.median(), g.d_ES.median(), g.d_RS.median()))

P()
P('4. THE FORWARD VERSION-A / VERSION-B GAP, FEATURE BY FEATURE')
P()
A = PD[(PD.pos == 'FWD') & (PD.version == 'clsA')].set_index('feature')
B = PD[(PD.pos == 'FWD') & (PD.version == 'clsB')].set_index('feature')
common = sorted(set(A.index) & set(B.index))
P('   %d professional historical features are offered to both forward datasets.' % len(common))
P('   clsA_FWD_multi selects %d; clsB_FWD_multi selects %d.'
  % (int(A.loc[common].selected.sum()), int(B.loc[common].selected.sum())))
P()
dd = pd.DataFrame(dict(eta2_A=A.loc[common].eta2, eta2_B=B.loc[common].eta2,
                       rho_A=A.loc[common].rho, rho_B=B.loc[common].rho,
                       cliff_A=A.loc[common].max_cliff, cliff_B=B.loc[common].max_cliff))
P('   paired medians:  eta^2 A %.4f vs B %.4f   |rho| A %.3f vs B %.3f   max|d| A %.3f vs B %.3f'
  % (dd.eta2_A.median(), dd.eta2_B.median(), dd.rho_A.median(), dd.rho_B.median(),
     dd.cliff_A.median(), dd.cliff_B.median()))
P('   eta^2 higher in A for %d of %d features; |rho| higher in A for %d; max|d| higher in A for %d.'
  % (int((dd.eta2_A > dd.eta2_B).sum()), len(dd), int((dd.rho_A > dd.rho_B).sum()),
     int((dd.cliff_A > dd.cliff_B).sum())))
P()
P('   The near misses in clsB_FWD_multi -- features at 1 criterion:')
nm = B.loc[common]
nm = nm[nm.n_criteria == 1].sort_values('eta2', ascending=False)
P('   %-32s %9s %9s %9s' % ('feature', 'eta^2', '|rho|', 'max|d|'))
P('   ' + '-' * 64)
for f, r in nm.head(12).iterrows():
    P('   %-32s %9.4f %9.3f %9.3f' % (f, r.eta2, r.rho, r.max_cliff))
P()
P('   Would the 15%% relaxation recover any of them? (needs 2 of: eta^2>=.0085, rho>=.085, d>=.12495)')
rec = B.loc[common]
rec = rec[(~rec.selected) & (((rec.eta2 >= 0.0085).astype(int) + (rec.rho >= 0.085).astype(int)
                             + (rec.max_cliff >= 0.12495).astype(int)) >= 2)]
P('      %d of the %d currently rejected features would be recovered: %s'
  % (len(rec), int((~B.loc[common].selected).sum()),
     ', '.join(rec.index.tolist()) if len(rec) else '(none)'))

with open(os.path.join(C.EV, 's16_discrepancy.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s16_population.csv, s16_stats.csv, s16_discrepancy.txt')
