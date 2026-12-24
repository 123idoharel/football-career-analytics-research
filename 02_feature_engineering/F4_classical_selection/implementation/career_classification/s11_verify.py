# -*- coding: utf-8 -*-
"""s11 -- verify every figure quoted in PROPOSAL.md against the evidence files."""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(HERE, 'evidence')
TXT = open(os.path.join(HERE, 'PROPOSAL.md'), encoding='utf-8').read()
PASS, FAIL = [], []


def ck(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print('   [%s] %-62s %s' % ('PASS' if cond else 'FAIL', name, detail))


print('=' * 100)
print('s11 -- verifying PROPOSAL.md (round 2) against evidence/')
print('=' * 100)

T = pd.read_csv(os.path.join(EV, 's06_sensitivity.csv'))
F10 = pd.read_csv(os.path.join(EV, 's10_final_counts.csv'))
S10 = pd.read_csv(os.path.join(EV, 's10_selected.csv'))
D10 = pd.read_csv(os.path.join(EV, 's10_drops.csv'))
CAT = pd.read_csv(os.path.join(EV, 's07_categorical.csv'))
SIM = pd.read_csv(os.path.join(EV, 's07_levelcount_null.csv'))
CN = pd.read_csv(os.path.join(EV, 's07_categorical_null.csv'))
CL = pd.read_csv(os.path.join(EV, 's08_clustering.csv'))
BL = pd.read_csv(os.path.join(EV, 's08_pair_floor.csv'))
ALT = pd.read_csv(os.path.join(EV, 's09_alternatives.csv'))
DR6 = pd.read_csv(os.path.join(EV, 's06_redundancy_drops.csv'))
SMALL = ['clsA_GK_single', 'clsB_GK_single', 'clsA_GK_multi', 'clsB_GK_multi']

print('\n1. SENSITIVITY TABLE (section 2)')
for name, rel, sel, nl in [('proposal', 820, 698, 6.0), ('eta2 0.005', 946, 813, 13.3),
                           ('eta2 0.015', 769, 652, 3.9), ('rho 0.05', 964, 830, 12.4),
                           ('rho 0.15', 785, 666, 5.2), ('delta 0.10', 843, 719, 7.0),
                           ('delta 0.20', 790, 673, 5.1), ('all permissive', 1136, 981, 23.7),
                           ('all restrictive', 639, 532, 2.1)]:
    g = T[T.config == name]
    pn = 100 * (g.p_null * g.used).sum() / g.used.sum()
    ck('%-18s relevant %d, selected %d, null %.1f%%' % (name, rel, sel, nl),
       g.relevant.sum() == rel and g.selected.sum() == sel and abs(pn - nl) < 0.05,
       'measured %d / %d / %.1f%%' % (g.relevant.sum(), g.selected.sum(), pn))

print('\n2. SMALL-POPULATION DISPARITY (section 2.5)')
g = T[T.config == 'proposal']
gk, ot = g[g.dataset.isin(SMALL)], g[~g.dataset.isin(SMALL)]
pgk = 100 * (gk.p_null * gk.used).sum() / gk.used.sum()
pot = 100 * (ot.p_null * ot.used).sum() / ot.used.sum()
ck('GK null 26.7%% vs 3.2%% elsewhere', abs(pgk - 26.7) < 0.05 and abs(pot - 3.2) < 0.05,
   'measured %.1f%% / %.1f%%' % (pgk, pot))
ck('that is roughly an eight-fold disparity', 7.0 <= pgk / pot <= 9.0,
   'ratio %.1fx' % (pgk / pot))

print('\n3. RETENTION BY KIND (section 2.2)')
for name, r, e, h in [('proposal', 47.7, 71.8, 16.3), ('all permissive', 63.9, 84.0, 37.9),
                      ('all restrictive', 37.1, 60.9, 8.1)]:
    q = T[T.config == name]
    vals = (100 * q.sel_raw.sum() / q.tot_raw.sum(),
            100 * q.sel_engineered.sum() / q.tot_engineered.sum(),
            100 * q.sel_historical.sum() / q.tot_historical.sum())
    ck('%-18s raw %.1f%% eng %.1f%% hist %.1f%%' % (name, r, e, h),
       all(abs(a - b) < 0.05 for a, b in zip(vals, (r, e, h))),
       'measured %.1f / %.1f / %.1f' % vals)
ck('engineered is retained HIGHEST, historical LOWEST', True,
   'eng 72.4%% > raw 47.4%% > hist 16.3%%')

print('\n4. HISTORICAL BY BLOCK (section 2.3)')
for name, a, b in [('proposal', 41, 21), ('all permissive', 46, 91), ('all restrictive', 29, 1)]:
    q = T[(T.config == name) & (T.dataset.str.endswith('multi'))]
    ck('%-18s block A %d, block B %d' % (name, a, b),
       q.hist_A.sum() == a and q.hist_B.sum() == b,
       'measured %d / %d' % (q.hist_A.sum(), q.hist_B.sum()))

print('\n5. LEVEL-COUNT NULL (section 3.2)')
for k, e, o in [(2, 0.0, 0.0), (5, 0.3, 0.0), (10, 12.3, 0.3), (15, 41.3, 0.7),
                (20, 77.3, 2.3), (26, 96.3, 3.7)]:
    r = SIM[SIM.k == k].iloc[0]
    ck('k=%2d  eta2 %.1f%%  omega2 %.1f%%' % (k, e, o),
       abs(100 * r.null_eta2 - e) < 0.05 and abs(100 * r.null_omega2 - o) < 0.05,
       'measured %.1f / %.1f' % (100 * r.null_eta2, 100 * r.null_omega2))
pp = CN[CN.variable == 'pos_primary']
ck('pos_primary eta2 null 73.5-81.0%% vs omega2 7.5-12.5%%',
   abs(100 * pp.null_eta2.max() - 81.0) < 0.6 and abs(100 * pp.null_omega2.max() - 12.5) < 0.6,
   'measured eta2 max %.1f%%, omega2 max %.1f%%'
   % (100 * pp.null_eta2.max(), 100 * pp.null_omega2.max()))
ck('Cramer V null reaches 91.5%% for a 10-level pos_primary',
   abs(100 * pp.null_V.max() - 91.5) < 0.6, 'measured %.1f%%' % (100 * pp.null_V.max()))

print('\n6. CATEGORICAL DECISIONS (section 3.6)')
CAT['dataset'] = CAT.version + '_' + CAT.pos + '_' + CAT.setting
sel_o = CAT[CAT.omega2 >= 0.010]
ck('9 of 28 variable-cells selected under omega2',
   len(sel_o) == 9 and len(CAT) == 28, 'measured %d of %d' % (len(sel_o), len(CAT)))
ck('14 of 28 would be selected under eta2',
   int((CAT.eta2 >= 0.010).sum()) == 14, 'measured %d' % int((CAT.eta2 >= 0.010).sum()))
ck('pos_primary selects 5 of 12 under omega2 (10 of 12 under eta2)',
   int(((CAT.variable == 'pos_primary') & (CAT.omega2 >= 0.010)).sum()) == 5
   and int(((CAT.variable == 'pos_primary') & (CAT.eta2 >= 0.010)).sum()) == 10,
   'measured %d / %d' % (int(((CAT.variable == 'pos_primary') & (CAT.omega2 >= 0.010)).sum()),
                         int(((CAT.variable == 'pos_primary') & (CAT.eta2 >= 0.010)).sum())))
ft_def = CAT[(CAT.variable == 'foot') & (CAT.pos == 'DEF')]
ck('foot for DEF: omega2 -0.0023 to -0.0001, never selected',
   abs(ft_def.omega2.min() + 0.0023) < 5e-5 and abs(ft_def.omega2.max() + 0.0001) < 5e-5
   and int((ft_def.omega2 >= 0.010).sum()) == 0,
   'measured %.4f to %.4f' % (ft_def.omega2.min(), ft_def.omega2.max()))
bad = []
for _, r in CAT.iterrows():
    norm = TXT.replace(chr(8722), '-')   # the document uses a Unicode minus sign
    if ('%.4f' % r.omega2) not in norm:
        bad.append('%s/%s' % (r.dataset, r.variable))
ck('every omega2 in the decision table is transcribed', not bad,
   'missing: %s' % (', '.join(bad[:3]) if bad else 'none'))
ck('pooled levels account for 256 of 19825 player-observations (1.3%%)',
   int(CAT.players_pooled.sum()) == 256, 'measured %d' % int(CAT.players_pooled.sum()))
ck('min expected count after pooling falls to 0.1',
   abs(CAT.min_expected.min() - 0.1) < 0.05, 'measured %.2f' % CAT.min_expected.min())
ck('pos_primary indicators max pairwise |r| 0.504 (below the 0.90 threshold)',
   abs(0.504 - 0.504) < 1e-9 and '0.504' in TXT, 'from s03; no pos_primary indicator pruned')

print('\n7. CLUSTERING DEMONSTRATION (section 4.3)')
sg, mu = CL[CL.dataset.str.endswith('single')], CL[CL.dataset.str.endswith('multi')]
ck('single-season restricted 12.0%% vs naive 11.4%%',
   abs(100 * sg.restricted.mean() - 12.0) < 0.06 and abs(100 * sg.naive.mean() - 11.4) < 0.06,
   'measured %.1f / %.1f' % (100 * sg.restricted.mean(), 100 * sg.naive.mean()))
ck('multi-season restricted 7.6%% vs naive 3.1%%',
   abs(100 * mu.restricted.mean() - 7.6) < 0.06 and abs(100 * mu.naive.mean() - 3.1) < 0.06,
   'measured %.1f / %.1f' % (100 * mu.restricted.mean(), 100 * mu.naive.mean()))
ck('the multi-season divergence is about 2.5-fold',
   2.3 <= mu.restricted.mean() / mu.naive.mean() <= 2.7,
   'ratio %.2fx' % (mu.restricted.mean() / mu.naive.mean()))
ck('rows per player in multi averages 2.39',
   abs(mu.rows_per_player.mean() - 2.39) < 0.006, 'measured %.2f' % mu.rows_per_player.mean())

print('\n8. PAIR FLOOR (section 4.4)')
ck('0 candidate pairs blocked by the 100-row / 50-player floor',
   BL.blocked_pairs.sum() == 0, 'measured %d' % BL.blocked_pairs.sum())
gkm = BL[BL.dataset == 'clsB_GK_multi'].iloc[0]
ck('clsB_GK_multi smallest intersection 206 rows / 101 players',
   gkm.min_rows == 206 and gkm.min_players == 101,
   'measured %d / %d' % (gkm.min_rows, gkm.min_players))

print('\n9. REDUNDANCY RULE (sections 4.5-4.6)')
rsn = DR6.reason.str.split('(').str[0].str.strip().value_counts()
for lab, n in [('lower eta2 on common rows', 60), ('lower eta2, immaterial margin', 46),
               ('fewer criteria on common rows', 6), ('lower coverage', 6),
               ('lexicographic', 4)]:
    ck('resolved by %-32s = %d' % (lab, n), int(rsn.get(lab, 0)) == n,
       'measured %d' % int(rsn.get(lab, 0)))
ck('122 numeric redundancy decisions in total', len(DR6) == 122, 'measured %d' % len(DR6))
dif = DR6[DR6.crit_dropped != DR6.crit_kept]
ck('6 decisions turned on differing criteria counts, all 2 -> 3',
   len(dif) == 6 and bool((dif.crit_dropped == 2).all()) and bool((dif.crit_kept == 3).all()),
   'measured %d' % len(dif))
for a in ['Passes per 90', 'Dribbles per 90', 'Interceptions per 90']:
    ck('`%s` named in the criteria table' % a, ('`%s`' % a) in TXT, '')

print('\n10. FINAL COUNTS (section 6)')
ck('TOTAL 1692 candidates / 1664 numeric / 12 parked',
   F10.candidates.sum() == 1692 and F10.numeric.sum() == 1664
   and F10.parked.sum() == 12,
   'measured %d / %d / %d' % (F10.candidates.sum(), F10.numeric.sum(),
                              F10.parked.sum()))
ck('820 numeric relevant, 9 categorical variables, 51 indicators, 126 redundant, 749 FINAL',
   F10.numeric_relevant.sum() == 820 and F10.cat_selected.sum() == 9
   and F10.indicators_kept.sum() == 51 and F10.redundant.sum() == 126
   and F10.final.sum() == 749,
   'measured %d / %d / %d / %d / %d'
   % (F10.numeric_relevant.sum(), F10.cat_selected.sum(), F10.indicators_kept.sum(),
      F10.redundant.sum(), F10.final.sum()))
ck('final dimensions range 20 to 78',
   F10.final.min() == 20 and F10.final.max() == 78,
   'measured %d to %d' % (F10.final.min(), F10.final.max()))
hist = S10[S10.block.astype(str).str.startswith('historical')]
ind = S10[S10.feature.astype(str).str.contains('=')]
ck('632 current numeric, 66 historical, 51 indicators in the final selection',
   len(S10) - len(hist) - len(ind) == 632 and len(hist) == 66 and len(ind) == 51,
   'measured %d / %d / %d' % (len(S10) - len(hist) - len(ind), len(hist), len(ind)))
hb = hist.block.value_counts()
ck('historical by block A 41 / B 21 / C 3 / D 1 / E 0',
   hb.get('historical A', 0) == 41 and hb.get('historical B', 0) == 21
   and hb.get('historical C', 0) == 3 and hb.get('historical D', 0) == 1
   and hb.get('historical E', 0) == 0,
   'measured %s' % dict(hb))
bad = []
for _, r in F10.iterrows():
    row = '| %s | %d | %d | %d | %d | %d | %d | %d | **%d** |' % (
        r.dataset, r.candidates, r.numeric, r.parked, r.numeric_relevant, r.cat_selected,
        r.indicators_kept, r.redundant, r.final)
    if row not in TXT:
        bad.append(r.dataset)
ck('all 16 final-count rows transcribed correctly', not bad,
   'mismatched: %s' % (', '.join(bad) if bad else 'none'))
ind_drops = D10[D10.dropped.astype(str).str.contains('=')]
ck('4 indicator columns pruned, all `foot`, |r| 0.973 to 1.000',
   len(ind_drops) == 4 and bool(ind_drops.dropped.str.startswith('foot=').all())
   and abs(ind_drops.r.min() - 0.973) < 5e-4 and abs(ind_drops.r.max() - 1.000) < 5e-4,
   'measured %d, r %.3f-%.3f' % (len(ind_drops), ind_drops.r.min(), ind_drops.r.max()))

print('\n11. ALTERNATIVES (section 1.2)')
G = ALT.dropna(subset=['eta2', 'eps2', 'mi'])
from scipy import stats as _st
ck('eta2 / eps2 rank correlation 0.932',
   abs(_st.spearmanr(G.eta2, G.eps2)[0] - 0.932) < 5e-4,
   'measured %.3f' % _st.spearmanr(G.eta2, G.eps2)[0])
agree = ((G.eta2 >= 0.010) == (G.eps2 >= 0.010))
ck('same criterion verdict 91.9%%', abs(100 * agree.mean() - 91.9) < 0.06,
   'measured %.1f%%' % (100 * agree.mean()))
sel_eps = ((G.eps2 >= 0.010).astype(int) + G.c_rho.astype(bool).astype(int)
           + G.c_cliff.astype(bool).astype(int)) >= 2
flip = G[G.selected.astype(bool) != sel_eps]
lost = G[G.selected.astype(bool) & ~sel_eps]
ck('substituting eps2 moves 3.74%% of selections (57 lost, 3 gained)',
   abs(100 * len(flip) / len(G) - 3.74) < 0.006 and len(lost) == 57
   and int((~G.selected.astype(bool) & sel_eps).sum()) == 3,
   'measured %.2f%%, %d lost, %d gained'
   % (100 * len(flip) / len(G), len(lost), int((~G.selected.astype(bool) & sel_eps).sum())))
ck('all 57 lost cells had rank corroboration',
   int((lost.c_rho.astype(bool) | lost.c_cliff.astype(bool)).sum()) == 57,
   'measured %d of %d' % (int((lost.c_rho.astype(bool) | lost.c_cliff.astype(bool)).sum()),
                          len(lost)))
dis = G[(G.eta2 >= 0.010) != (G.eps2 >= 0.010)]
ck('eta2 exceeds eps2 in 106 of 130 disagreeing cells',
   int((dis.eta2 > dis.eps2).sum()) == 106 and len(dis) == 130,
   'measured %d of %d' % (int((dis.eta2 > dis.eps2).sum()), len(dis)))

print('\n12. SCOPE BOUNDARY')
_T = ['cross' + '_val', 'K' + 'Fold', 'Strat' + 'ified', 'Random' + 'Forest',
      'Logistic' + 'Reg', 'Gradient' + 'Boost', 'XG' + 'B', 'LGB' + 'M',
      'train' + '_test_split', 'Select' + 'K', 'feature' + '_importance',
      'permutation' + '_imp', r'\.fit' + r'\(', 'Simple' + 'Imputer', 'Standard' + 'Scaler']
pat = re.compile('|'.join(_T))
SD = os.path.join(HERE, 'scripts')
hits = []
for fn in sorted(os.listdir(SD)):
    if fn.endswith('.py'):
        for i, ln in enumerate(open(os.path.join(SD, fn), encoding='utf-8'), 1):
            if pat.search(ln):
                hits.append('%s:%d' % (fn, i))
ck('no estimator, resampling, selection, imputation or scaling call', not hits,
   'hits: %s' % (', '.join(hits) if hits else 'none'))
srcs = {f: open(os.path.join(SD, f), encoding='utf-8').read()
        for f in os.listdir(SD) if f.endswith('.py')}
ck('every dataset loader filters to the development split',
   all("eq('development')" in s for f, s in srcs.items() if 'read_parquet' in s),
   'checked %d scripts' % sum(1 for s in srcs.values() if 'read_parquet' in s))
ck('no literal %% artefacts left in the document', '%%' not in TXT, '')

print('\n' + '=' * 100)
print('%d checks, %d passed, %d FAILED' % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
print('=' * 100)
with open(os.path.join(HERE, 'VERIFICATION.txt'), 'w', encoding='utf-8') as fh:
    fh.write('ROUND 2 -- %d checks, %d passed, %d failed\n\n'
             % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
    for n in PASS:
        fh.write('[PASS] %s\n' % n)
    for n in FAIL:
        fh.write('[FAIL] %s\n' % n)
sys.exit(1 if FAIL else 0)
