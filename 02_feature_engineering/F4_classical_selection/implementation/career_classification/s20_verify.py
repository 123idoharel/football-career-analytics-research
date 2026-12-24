# -*- coding: utf-8 -*-
"""s20 -- verify every figure quoted in PROPOSAL.md (consolidated) against the evidence files."""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

import s05_core as C
import s05b_prune as FP

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(HERE, 'evidence')
TXT = open(os.path.join(HERE, 'PROPOSAL.md'), encoding='utf-8').read()
NORM = TXT.replace(chr(8722), '-').replace('‑', '-')
PASS, FAIL = [], []


def ck(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print('   [%s] %-62s %s' % ('PASS' if cond else 'FAIL', name, detail))


def has(*frags):
    return all(f.replace(chr(8722), '-') in NORM for f in frags)


#  Line-wrap-insensitive variant, for phrases that straddle a newline plus indentation.
FLAT = ' '.join(NORM.split())


def hasf(*frags):
    return all(' '.join(f.replace(chr(8722), '-').split()) in FLAT for f in frags)


print('=' * 108)
print('s20 -- verifying PROPOSAL.md (consolidated) against evidence/')
print('=' * 108)

T18 = pd.read_csv(os.path.join(EV, 's18_sensitivity.csv'))
S18 = pd.read_csv(os.path.join(EV, 's18_selected.csv'))
D18 = pd.read_csv(os.path.join(EV, 's18b_drops.csv'))
P18 = pd.read_csv(os.path.join(EV, 's18b_pair_floor.csv'))
T19 = pd.read_csv(os.path.join(EV, 's19_somers.csv'))
T13 = pd.read_csv(os.path.join(EV, 's13_configs.csv'))
G13 = pd.read_csv(os.path.join(EV, 's13_gained.csv'))
R13 = pd.read_csv(os.path.join(EV, 's13_retained.csv'))
T14 = pd.read_csv(os.path.join(EV, 's14_rules.csv'))
T15 = pd.read_csv(os.path.join(EV, 's15_measures.csv'))
SS = pd.read_csv(os.path.join(EV, 's16_stats.csv'))
VB = pd.read_csv(os.path.join(EV, 's16b_variance.csv'))
CAT = pd.read_csv(os.path.join(EV, 's07_categorical.csv'))
LVL = pd.read_csv(os.path.join(EV, 's07_levelcount_null.csv'))
ALT = pd.read_csv(os.path.join(EV, 's09_alternatives.csv'))
CLU = pd.read_csv(os.path.join(EV, 's08_clustering.csv'))
H12 = pd.read_csv(os.path.join(EV, 's12_historical.csv'))
SMALL = ['clsA_GK_single', 'clsB_GK_single', 'clsA_GK_multi', 'clsB_GK_multi']
CAT6 = ['raw professional', 'engineered current', 'economic information',
        'other current context', 'economic development', 'professional development',
        'other historical']


def g(pct):
    return T18[T18.pct == pct]


def wn(gg, col):
    return 100 * (gg[col] * gg.used).sum() / gg.used.sum()


def fdp(gg, nc, oc):
    n, o = wn(gg, nc) / 100, wn(gg, oc) / 100
    return 100 * n * ((1 - o) / (1 - n)) / o


# ----------------------------------------------------------------- 1. the adopted configuration
print('\n1. THE ADOPTED CONFIGURATION')
a = g(15)
ck('thresholds 0.0085 / 0.085 / 0.12495',
   has('0.0085', '0.085', '0.12495')
   and abs(a.eta2_t.iloc[0] - 0.0085) < 1e-9 and abs(a.rho_t.iloc[0] - 0.085) < 1e-9
   and abs(a.delta_t.iloc[0] - 0.12495) < 1e-9)
ck('1,692 candidate variables', a.cand_total.sum() == 1692 and has('1,692'))
ck('1,664 numeric + 28 categorical variables',
   a.cand_numeric.sum() == 1664 and a.cand_cat.sum() == 28 and has('1,664', '28 unordered categorical'))
ck('796 selected candidates (47.0%)',
   a.cand_final.sum() == 796 and abs(100 * 796 / 1692 - 47.0) < 0.05 and has('796', '47.0%'))
ck('838 feature columns', a.col_final.sum() == 838 and has('838'))
ck('787 numeric + 51 indicators = 838',
   a.col_numeric_final.sum() == 787 and a.col_ind_final.sum() == 51
   and 787 + 51 == 838 and has('787', '51'))
ck('9 categorical variables selected -> 55 indicators',
   int(CAT.sel_omega2.sum()) == 9 and has('9 selected categorical', '55 indicator'))
#  the one permitted occurrence is the explicit warning against the error itself
ck('no "838 of 1,692" unit-mixing outside the warning that names it',
   len(re.findall(r'838[^.]{0,40}(?:of|out of|/)\s*1,692', NORM)) == 1
   and has('would be a\ncategory error'),
   '%d occurrence(s)' % len(re.findall(r'838[^.]{0,40}(?:of|out of|/)\s*1,692', NORM)))

# ----------------------------------------------------------------- 2. literature starting point
print('\n2. LITERATURE-BASED STARTING POINT')
ck('Cohen / Romano / Hall cited',
   has('Cohen, J. (1988)', 'Romano', 'Hall, M. A. (1999)'))
ck('conventions distinguished from validated FS thresholds',
   has('established effect-size convention')
   and has('conventions for describing an effect, not thresholds validated for feature selection'))
ck('0.147 ~ 57% of cross-pairs', has('0.147', '57%'))
e = T15[(T15.max_cliff.abs() >= 0.147) | True]
es_only = T15[(T15.d_ES.abs() >= 0.147) & (T15.d_RE.abs() < 0.10)]
ck('216 Elite->Superstar-only cells, 80 selected, 53 fail Spearman',
   len(es_only) == 216 and int(es_only.selected.sum()) == 80
   and int((es_only[es_only.selected] & ~es_only[es_only.selected].c_rho.astype(bool)).any(axis=1).sum()
           if False else (es_only[es_only.selected].c_rho == False).sum()) == 53
   and has('216 cells', '53 fail Spearman'),
   '%d / %d / %d' % (len(es_only), int(es_only.selected.sum()),
                     int((es_only[es_only.selected].c_rho == False).sum())))
gkz = T15[(T15.pos == 'GK') & (T15.rho.abs() < 0.005) & (T15.max_cliff.abs() >= 0.20)]
ck('two GK features with rho ~ 0 and Cliff 0.230 / 0.259',
   has('0.230', '0.259') and len(gkz) >= 2,
   'deltas %s' % sorted(np.round(gkz.max_cliff.abs(), 3))[-2:])

# ----------------------------------------------------------------- 3. the 2-of-3 rule
print('\n3. THE DECISION RULE')
rr = {r: T14[T14.rule == r] for r in ['R1', 'R2', 'R3', 'R4', 'R5']}
#  every ratio in the document is the COMPLETE-procedure ratio (obs_fin / null_fin)
RULE_EXP = [('R5', '1-of-3', 980, 26.5, 23.3, 2.41),
            ('R1', '2-of-3', 749, 6.0, 5.4, 7.81),
            ('R3', 'IUT', 763, 6.6, 5.9, 7.24),
            ('R2', '2-of-3 at -15%', 838, 9.1, 8.2, 5.84)]
for key, lab, cols, nr, nf, ratio in RULE_EXP:
    q = rr[key]
    got = (q.final.sum(), wn(q, 'null_rel'), wn(q, 'null_fin'),
           wn(q, 'obs_fin') / wn(q, 'null_fin'))
    ck('%s (%s) = %d columns, null %.1f / %.1f, ratio %.2f' % (lab, key, cols, nr, nf, ratio),
       got[0] == cols and abs(got[1] - nr) < 0.15 and abs(got[2] - nf) < 0.15
       and abs(got[3] - ratio) < 0.02
       and has(str(cols), '%.1f%%' % nr, '%.1f%%' % nf, '%.2f' % ratio),
       '%d %.1f %.1f %.2f' % got)
ck('R4 (Fisher+BH) = 837 columns, null 0.2%',
   rr['R4'].final.sum() == 837 and wn(rr['R4'], 'null_fin') < 0.35 and has('837', '0.2%'))
ck('relevance-stage ratios also quoted (2.47 / 8.24 / 7.60 / 6.06)',
   all(abs(wn(rr[k], 'obs_rel') / wn(rr[k], 'null_rel') - e) < 0.02
       for k, e in [('R5', 2.47), ('R1', 8.24), ('R3', 7.60), ('R2', 6.06)])
   and has('2.47 / 8.24 /', '7.60 / 6.06'))
#  the IUT escape route is measured as R3's relevant set minus R1's
iut_extra = rr['R3'].relevant.sum() - rr['R1'].relevant.sum()
ck('IUT escape route admits 14 of 1,652 cells (0.85%)',
   iut_extra == 14 and abs(100 * iut_extra / 1652 - 0.85) < 0.01
   and has('14 feature-cells out of', '0.85%'),
   '%d cells = %.2f%%' % (iut_extra, 100 * iut_extra / 1652))
rat = rr['R4'].set_index('dataset').final / rr['R1'].set_index('dataset').final
NROWS = pd.Series({C.tag(v, p_, s): len(C.dataset_stats(v, p_, s, 0, 0)['y'])
                   for s in C.SETTINGS for v in C.VERS for p_ in C.POS})
ck('R4/R1 ranges 0.50 (clsA_GK_single, 110 rows) to 1.50 (clsB_DEF_single, 1,154 rows)',
   abs(rat.min() - 0.50) < 0.01 and abs(rat.max() - 1.50) < 0.01
   and rat.idxmin() == 'clsA_GK_single' and rat.idxmax() == 'clsB_DEF_single'
   and NROWS['clsA_GK_single'] == 110 and NROWS['clsB_DEF_single'] == 1154
   and all(f in ' '.join(NORM.split())
           for f in ('110 rows', '1,154 rows', '0.50', '1.50')),
   '%.2f (%s) .. %.2f (%s)' % (rat.min(), rat.idxmin(), rat.max(), rat.idxmax()))
ck('R4/R1 correlates 0.879 with population size, 0.735 with pool size',
   abs(stats.spearmanr(rat, NROWS[rat.index])[0] - 0.879) < 0.004
   and abs(stats.spearmanr(rat, rr['R1'].set_index('dataset').used[rat.index])[0]
           - 0.735) < 0.004
   and has('0.879', '0.735'),
   '%.3f / %.3f' % (stats.spearmanr(rat, NROWS[rat.index])[0],
                    stats.spearmanr(rat, rr['R1'].set_index('dataset').used[rat.index])[0]))
ck('A5_max_fee_log named as the 3-of-3 casualty', has('A5_max_fee_log'))
ck('BH described as FDR <= q, NOT as an FDP estimate',
   has('is also **not** an FDP estimate') or has('not** an FDP') or has('NOT an FDP'))

# ----------------------------------------------------------------- 4. the sensitivity ladder
print('\n4. SENSITIVITY LADDER')
EXP_CAND = {0: (829, 707), 15: (925, 796), 30: (1022, 881), 50: (1183, 1022)}
EXP_COL = {0: (875, 126, 749), 15: (971, 133, 838), 30: (1068, 145, 923), 50: (1229, 165, 1064)}
for pct in [0, 15, 30, 50]:
    gg = g(pct)
    cr, cf = EXP_CAND[pct]
    ck('%d%%: candidates %d relevant / %d final' % (pct, cr, cf),
       gg.cand_rel.sum() == cr and gg.cand_final.sum() == cf
       and has(str(cr), str(cf)),
       '%d / %d' % (gg.cand_rel.sum(), gg.cand_final.sum()))
    rl, rd, fn = EXP_COL[pct]
    ck('%d%%: columns %d relevant / %d removed / %d final' % (pct, rl, rd, fn),
       gg.col_rel.sum() == rl and gg.redundant.sum() == rd and gg.col_final.sum() == fn,
       '%d / %d / %d' % (gg.col_rel.sum(), gg.redundant.sum(), gg.col_final.sum()))
ck('indicator count constant at 51 across the ladder',
   set(g(p).col_ind_final.sum() for p in [0, 15, 30, 50]) == {51}
   and has('indicator count is constant'))

print('\n   block retention')
EXP_B = {'raw professional': (924, 416, 473, 525, 598),
         'engineered current': (156, 112, 121, 127, 131),
         'economic information': (32, 32, 32, 32, 32),
         'other current context': (172, 123, 127, 129, 137),
         'economic development': (48, 41, 43, 44, 46),
         'professional development': (312, 21, 35, 55, 102),
         'other historical': (48, 4, 7, 11, 18)}
for b, (tot, v0, v15, v30, v50) in EXP_B.items():
    got = (g(0)['tot_' + b].sum(), g(0)['fin_' + b].sum(), g(15)['fin_' + b].sum(),
           g(30)['fin_' + b].sum(), g(50)['fin_' + b].sum())
    ck('   %s %d -> %d/%d/%d/%d' % (b, tot, v0, v15, v30, v50),
       got == (tot, v0, v15, v30, v50), str(got))
ck('   block offered totals sum to 1,692',
   sum(g(0)['tot_' + b].sum() for b in CAT6) == 1692)
ck('raw professional gains +57, professional development +14 at 15%',
   g(15)['fin_raw professional'].sum() - g(0)['fin_raw professional'].sum() == 57
   and g(15)['fin_professional development'].sum()
   - g(0)['fin_professional development'].sum() == 14
   and has('+57', '+14'))

print('\n   permutation null and the trade-off')
EXP_N = {0: (6.0, 5.4, 49.6, 42.3, 7.81, 7.8),
         15: (9.1, 8.2, 55.4, 47.6, 5.84, 9.8),
         30: (14.2, 12.5, 61.3, 52.8, 4.21, 12.8),
         50: (26.9, 23.5, 71.1, 61.3, 2.60, 19.4)}
for pct, (nr, nf, orl, of, ratio, f) in EXP_N.items():
    gg = g(pct)
    got = (wn(gg, 'null_rel'), wn(gg, 'null_fin'), wn(gg, 'obs_rel'), wn(gg, 'obs_fin'),
           wn(gg, 'obs_fin') / wn(gg, 'null_fin'), fdp(gg, 'null_fin', 'obs_fin'))
    ck('%d%%: null %.1f/%.1f obs %.1f/%.1f ratio %.2f fdp %.1f'
       % (pct, nr, nf, orl, of, ratio, f),
       all(abs(x - e) < 0.08 for x, e in zip(got, (nr, nf, orl, of, ratio, f))),
       '%.1f %.1f %.1f %.1f %.2f %.1f' % got)
exc = {p: wn(g(p), 'obs_fin') - wn(g(p), 'null_fin') for p in [0, 15, 30, 50]}
ck('excess 36.8 / 39.5 / 40.3 / 37.8',
   all(abs(exc[p] - e) < 0.08 for p, e in zip([0, 15, 30, 50], [36.8, 39.5, 40.3, 37.8])),
   '%.1f %.1f %.1f %.1f' % tuple(exc[p] for p in [0, 15, 30, 50]))
ck('marginal pass-rate gap +2.7 / +0.8 / -2.5',
   abs((exc[15] - exc[0]) - 2.7) < 0.08 and abs((exc[30] - exc[15]) - 0.8) < 0.08
   and abs((exc[50] - exc[30]) + 2.5) < 0.08 and has('+2.7', '+0.8')
   and (has('narrows by\n2.5 points') or has('narrows by 2.5') or has('falls by 2.5')))
ck('the gap is NOT presented as a quantity of genuine signal',
   has('not** a count or a proportion of genuine predictive signal')
   and has('must not\nbe read as'))
ck('ratio falls monotonically',
   all(wn(g(p), 'obs_fin') / wn(g(p), 'null_fin')
       > wn(g(q), 'obs_fin') / wn(g(q), 'null_fin')
       for p, q in [(0, 15), (15, 30), (30, 50)]))

print('\n   per-dataset ladder table')
bad = []
for _, r in T18.iterrows():
    cell = '%d / %.0f%%' % (r.col_final, 100 * r.null_fin)
    if cell not in NORM:
        bad.append((r.dataset, r.pct, cell))
ck('every per-dataset "columns / null" cell appears in the document',
   not bad, str(bad[:3]))

print('\n   goalkeeper limitation')
EXP_GK = {0: (114, 24.6, 635, 2.8), 15: (123, 32.4, 715, 4.9),
          30: (132, 40.7, 791, 8.7), 50: (150, 54.5, 914, 19.3)}
for pct, (gc, gn, oc, on) in EXP_GK.items():
    gg = g(pct)
    gk, ot = gg[gg.dataset.isin(SMALL)], gg[~gg.dataset.isin(SMALL)]
    got = (gk.col_final.sum(), wn(gk, 'null_fin'), ot.col_final.sum(), wn(ot, 'null_fin'))
    ck('%d%%: GK %d / %.1f%%  other %d / %.1f%%' % (pct, gc, gn, oc, on),
       got[0] == gc and got[2] == oc and abs(got[1] - gn) < 0.1 and abs(got[3] - on) < 0.1,
       '%d %.1f %d %.1f' % got)
ck('GK populations 110-211 distinct players',
   has('110', '211') and has('1,154'))

# ----------------------------------------------------------------- 5. justification
print('\n5. JUSTIFICATION FOR THE RELAXATION')
o0 = set(R13[(R13.config == 'original') & R13.final].feature + '|'
         + R13[(R13.config == 'original') & R13.final].dataset)
o15 = set(R13[(R13.config == 'relaxed15') & R13.final].feature + '|'
          + R13[(R13.config == 'relaxed15') & R13.final].dataset)
ck('strictly nested: 0 features lost',
   len(o0 - o15) == 0 and has('0 losses') and has('strictly nested'),
   '%d lost' % len(o0 - o15))
ck('Jaccard 0.887',
   abs(len(o0 & o15) / len(o0 | o15) - 0.887) < 0.002 and has('0.887'),
   '%.4f' % (len(o0 & o15) / len(o0 | o15)))
ck('96 gained at relevance, 89 survive, 7 displaced',
   len(G13) == 96 and int(G13.survives_redundancy.sum()) == 89
   and len(G13) - int(G13.survives_redundancy.sum()) == 7 and has('96 ', '89 survive', '7 '),
   '%d / %d' % (len(G13), int(G13.survives_redundancy.sum())))
ck('+89 columns (749 -> 838)',
   g(15).col_final.sum() - g(0).col_final.sum() == 89 and has('+89'))
pdm = SS[(SS.block6 == 'professional development') & (SS.setting == 'multi')]
ck('professional development median eta2 0.0023 / rho 0.035 / cliff 0.097',
   abs(pdm.eta2.median() - 0.0023) < 0.0002
   and abs(pdm.rho.abs().median() - 0.035) < 0.002
   and abs(pdm.max_cliff.abs().median() - 0.097) < 0.003
   and has('0.0023', '0.035', '0.097'),
   '%.4f %.3f %.3f' % (pdm.eta2.median(), pdm.rho.abs().median(),
                       pdm.max_cliff.abs().median()))
rwm = SS[(SS.block6 == 'raw professional') & (SS.setting == 'multi')]
ck('raw professional median eta2 0.0149 / rho 0.115 / cliff 0.250',
   abs(rwm.eta2.median() - 0.0149) < 0.0004
   and abs(rwm.rho.abs().median() - 0.115) < 0.003
   and abs(rwm.max_cliff.abs().median() - 0.250) < 0.004
   and has('0.0149', '0.115', '0.250') and has('multi-season datasets**'),
   '%.4f %.3f %.3f' % (rwm.eta2.median(), rwm.rho.abs().median(),
                       rwm.max_cliff.abs().median()))
ck('NO claim that the relaxation improves predictive performance',
   has('not an empirically') and has('is a research-design decision')
   and not re.search(r'(better|improved|superior)\s+predictive\s+performance(?!\b.{0,80}not)',
                     NORM.replace('produces better predictive\nperformance', 'XX')))
ck('explicit: excluded features are not shown to be uninformative',
   has('nothing here shows that the features *excluded*')
   or has('not the same as having no predictive contribution'))

# ----------------------------------------------------------------- 6. measures
print('\n6. ASSOCIATION MEASURES')
A = ALT.dropna(subset=['eta2', 'eps2'])
_alt_eps = ((A.eps2 >= 0.01).astype(int) + A.c_rho.astype(int)
            + A.c_cliff.astype(int)) >= 2
_chg = A[_alt_eps != A.selected]
ck('eps2: corr 0.9351, agrees 92.1%, 61 selections change (3.69%)',
   abs(stats.spearmanr(A.eta2, A.eps2)[0] - 0.9351) < 0.001
   and abs(100 * ((A.eta2 >= 0.01) == (A.eps2 >= 0.01)).mean() - 92.1) < 0.1
   and len(_chg) == 61 and abs(100 * (_alt_eps != A.selected).mean() - 3.69) < 0.02
   and has('0.9351', '92.1%', '61 selections', '3.69%'),
   '%.4f %.1f%% %d' % (stats.spearmanr(A.eta2, A.eps2)[0],
                       100 * ((A.eta2 >= 0.01) == (A.eps2 >= 0.01)).mean(), len(_chg)))
ck('all 61 eps2-affected cells passed >= 1 rank criterion anyway',
   int((_chg.c_rho.astype(int) + _chg.c_cliff.astype(int) >= 1).sum()) == 61
   and has('all 61 of those cells passed at least one rank-based criterion'))
ck('MI rank corr 0.6808 (NOT 0.902) and rejected on the threshold, not on agreement',
   abs(stats.spearmanr(A.eta2, A.mi.fillna(0))[0] - 0.6808) < 0.001
   and has('0.6808') and '0.902' not in NORM
   and has('no value of mutual information that corresponds to a "small"'),
   '%.4f' % stats.spearmanr(A.eta2, A.mi.fillna(0))[0])
nm = T15[(T15.rho.abs() < 0.05) & (T15.max_cliff.abs() >= 0.147)]
ck('120 non-monotonic cells; dCor flags 6 (5.0%); 2-of-3 selects 16 (13.3%)',
   len(nm) == 120 and int((nm.dcor_p < 0.05).sum()) == 6
   and int(nm.selected.sum()) == 16 and has('120', '6 (5.0%)', '16 (13.3%)'),
   '%d / %d / %d' % (len(nm), int((nm.dcor_p < 0.05).sum()), int(nm.selected.sum())))
ck('clustering named as not a measure problem',
   has('not a measure problem') or has('are not a measure problem'))
ck('adding a 4th criterion to 2-of-m makes selection strictly easier',
   has('strictly easier'))

print('\n   Somers D correction')
G19 = T19.dropna(subset=['rho', 'somers_dyx', 'tau_c', 'tau_b'])
ck("Somers' D(Y|X) formula stated as (C - D) / (n0 - Tx)",
   has('(C - D) / (n', '- T_x)') or has('(C − D) / (n₀ − T_x)'))
ck('tau-b / tau-c / Somers distinguished as different coefficients',
   has('Stuart') and has('Kendall') and has('asymmetric'))
for lab, col, med in [("Somers' D", 'somers_dyx', 0.0465), ('tau-c', 'tau_c', 0.0648),
                      ('tau-b', 'tau_b', 0.0726), ('rho', 'rho', 0.0881)]:
    ck('   median |%s| = %.4f' % (lab, med),
       abs(G19[col].median() - med) < 0.0002 and has('%.4f' % med),
       '%.4f' % G19[col].median())
ck("Somers' D rank corr with rho = 0.9707 (NOT 0.9934)",
   abs(stats.spearmanr(G19.rho, G19.somers_dyx)[0] - 0.9707) < 0.001
   and has('0.9707')
   and not re.search(r"Somers[^.]{0,60}0\.9934", NORM),
   '%.4f' % stats.spearmanr(G19.rho, G19.somers_dyx)[0])
ck('tau-c rank corr with rho = 0.9934',
   abs(stats.spearmanr(G19.rho, G19.tau_c)[0] - 0.9934) < 0.001 and has('0.9934'))
br = G19.c_rho.mean()
thr = float(np.quantile(G19.somers_dyx.dropna(), 1 - br))
alt = ((G19.c_eta2.astype(int) + (G19.somers_dyx >= thr).astype(int)
        + G19.c_cliff.astype(int)) >= 2)
ck('rate-matched substitution moves 8 of 1,652 (0.48%)',
   int((alt != G19.selected).sum()) == 8 and has('8 of 1,652', '0.48%'),
   '%d' % int((alt != G19.selected).sum()))
ck('Somers/tau-c lack a published small-effect benchmark (stated)',
   has('no published small-effect benchmark') or has('category error'))

# ----------------------------------------------------------------- 7. categorical procedure
print('\n7. CATEGORICAL PROCEDURE')
ck('order of operations: pool -> assess -> select -> encode',
   has('pool', 'assess', 'select', 'encode'))
for k, e, o in [(2, 0.0, 0.0), (10, 12.3, 0.3), (15, 41.3, 0.7), (20, 77.3, 2.3), (26, 96.3, 3.7)]:
    row = LVL[LVL.k == k]
    ck('   level-count null k=%d: eta2 %.1f%% / omega2 %.1f%%' % (k, e, o),
       len(row) == 1 and abs(100 * row.null_eta2.iloc[0] - e) < 0.1
       and abs(100 * row.null_omega2.iloc[0] - o) < 0.1 and has('%.1f%%' % e),
       '%.1f / %.1f' % (100 * row.null_eta2.iloc[0], 100 * row.null_omega2.iloc[0]))
ck('9 of 28 variable-cells select',
   int(CAT.sel_omega2.sum()) == 9 and len(CAT) == 28 and has('9 of 28'))
sel = CAT[CAT.sel_omega2]
EXPC = {('foot', 'clsB_GK_multi'): 0.0282, ('foot', 'clsA_FWD_single'): 0.0170,
        ('foot', 'clsA_FWD_multi'): 0.0296, ('foot', 'clsB_FWD_multi'): 0.0103,
        ('pos_primary', 'clsA_FWD_single'): 0.0141, ('pos_primary', 'clsB_FWD_single'): 0.0227,
        ('pos_primary', 'clsA_FWD_multi'): 0.0219, ('pos_primary', 'clsB_FWD_multi'): 0.0121,
        ('pos_primary', 'clsB_MID_multi'): 0.0137}
okc = []
for _, r in sel.iterrows():
    key = (r.variable, '%s_%s_%s' % (r.version, r.pos, r.setting))
    okc.append(key in EXPC and abs(r.omega2 - EXPC[key]) < 0.0002
               and has('%.4f' % EXPC[key]))
ck('every selected categorical omega2 matches the document',
   len(okc) == 9 and all(okc))
ck('defenders select neither variable',
   int(sel[sel.pos == 'DEF'].shape[0]) == 0 and has('For defenders neither variable selects'))
ck('pooling costs 256 of 19,825 observations (1.3%)',
   int(CAT.players_pooled.sum()) == 256 and has('256 of 19,825', '1.3%'),
   '%d' % int(CAT.players_pooled.sum()))
ck("Cramer's V rejected: order discarded, min expected 0.1, null 91.5%",
   has('0.1', '91.5%') and has('discards the target'))
ck('single-criterion rule for categoricals stated as such',
   has('judged on one criterion') or has('single-criterion rule is stated as such'))

# ----------------------------------------------------------------- 8. redundancy
print('\n8. REDUNDANCY PROCEDURE')


def bucket(w):
    if w.startswith('fewer criteria'):
        return 1
    if w.startswith('lower eta2 on common'):
        return 2
    if w.startswith('lower coverage'):
        return 3
    if w.startswith('lower eta2, immaterial'):
        return 4
    return 5


D18['step'] = D18.reason.map(bucket)
#  The AUTHORITATIVE breakdown is the frozen implementation's, which applies the adopted thresholds
#  at step 1 as well. s18b (the pipeline) counted step-1 criteria at the literature benchmarks --
#  see the correction box in PROPOSAL.md section 4.5. Both are checked here.
FROZ = pd.read_csv(os.path.join(HERE, 'final', 'decide', 'redundancy.csv'))
EXPD = {1: 5, 2: 60, 3: 6, 4: 57, 5: 5}
ck('133 redundancy decisions at the adopted configuration',
   len(D18) == 133 and len(FROZ) == 133 and g(15).redundant.sum() == 133 and has('**133**'))
for st, n in EXPD.items():
    ck('   step %d resolves %d decisions (frozen implementation)' % (st, n),
       int((FROZ.step == st).sum()) == n, '%d' % int((FROZ.step == st).sum()))
ck('the pipeline/frozen discrepancy is documented: 13 vs 5 at step 1, 8 decisions moved',
   int((D18.step == 1).sum()) == 13 and int((FROZ.step == 1).sum()) == 5
   and int((D18.step == 4).sum()) == 49 and int((FROZ.step == 4).sum()) == 57
   and has('13 / 60 / 6 / 49 / 5', '5 / 60 / 6 / 57 / 5')
   and has('without threshold arguments') and has('eight decisions move from step 1 to step 4'))
ck('the one resulting selection difference is named exactly',
   has('BA_key_passes_slope', 'BA_key_passes_vs_mean_prior', '0.911')
   and has('one tied pair in'))
ck('without step 4, 62 of 133 would fall to the alphabet; with it, 5',
   int(FROZ.step.isin([4, 5]).sum()) == 62 and int((FROZ.step == 5).sum()) == 5
   and has('62 of the 133', '5 do'))
ck('step 1 examples match the frozen record (r = 0.952 / 0.913 / 0.924 / 0.916 / 0.907)',
   has('0.952', '0.913', '0.924', '0.916', '0.907')
   and sorted(round(float(x), 3) for x in FROZ[FROZ.step == 1].r)
   == [0.907, 0.913, 0.916, 0.924, 0.952],
   str(sorted(round(float(x), 3) for x in FROZ[FROZ.step == 1].r)))
ind = D18[D18.dropped_is_indicator]
ck('4 indicator columns pruned, all foot, r 0.973 to 1.000',
   len(ind) == 4 and set(c.split('=')[0] for c in ind.dropped) == {'foot'}
   and abs(ind.r.min() - 0.973) < 0.001 and abs(ind.r.max() - 1.000) < 0.001
   and has('Four indicator columns', '0.973', '1.000'))
ck('pair floor non-binding: 0 blocked, min 102 rows / 102 players',
   P18.blocked_pairs.sum() == 0 and P18.min_rows.min() == 102
   and P18.min_players.min() == 102 and has('0 pairs are blocked', '102 rows / 102 players'))
ck('ETA2_MATERIAL = 0.005 = half the relevance threshold',
   abs(C.ETA2_MATERIAL - 0.005) < 1e-9 and has('0.005'))
ck('10 of 133 decisions have incomplete overlap (6 coverage, 4 material eta2)',
   has('10 of the 133', '6 resolved on coverage, 4 on a'))
ck('step 4 named an ordering device, not a significance claim',
   has('ordering device'))

# ----------------------------------------------------------------- 9. the null
print('\n9. THE PERMUTATION NULL')
sg = CLU[CLU.dataset.str.endswith('single')]
mg = CLU[CLU.dataset.str.endswith('multi')]
ck('single-season: restricted 12.0% vs naive 11.4%',
   abs(100 * sg.restricted.mean() - 12.0) < 0.15
   and abs(100 * sg.naive.mean() - 11.4) < 0.15 and has('12.0%', '11.4%'),
   '%.1f / %.1f' % (100 * sg.restricted.mean(), 100 * sg.naive.mean()))
ck('multi-season: restricted 7.6% vs naive 3.1% (2.5x)',
   abs(100 * mg.restricted.mean() - 7.6) < 0.15
   and abs(100 * mg.naive.mean() - 3.1) < 0.15
   and abs(mg.restricted.mean() / mg.naive.mean() - 2.5) < 0.12
   and has('7.6%', '3.1%', '2.5'),
   '%.1f / %.1f' % (100 * mg.restricted.mean(), 100 * mg.naive.mean()))
ck('effect sizes alone do not neutralise clustering (stated)',
   has('do not neutralise clustering') or has('effect sizes alone'))
_flat = ' '.join(NORM.split())
ck('null pass rate and FDP defined as DIFFERENT quantities',
   'are different quantities' in _flat
   and 'admits **when the labels carry no information**' in _flat
   and 'the features the rule **actually selects** that are uninformative' in _flat)
ck('Storey pi0 formula and all three assumptions stated',
   has('(1 - observed) / (1 - null)') and has('(a)') and has('(b)') and has('(c)')
   and has('an estimate, not a bound'))
ck('8.2% (null) and 9.8% (FDP) both present and labelled',
   abs(wn(g(15), 'null_fin') - 8.2) < 0.08
   and abs(fdp(g(15), 'null_fin', 'obs_fin') - 9.8) < 0.08
   and has('**8.2%**', '**9.8%**'))

# ----------------------------------------------------------------- 10. discrepancies
print('\n10. POSITION AND CATEGORY DIAGNOSTICS')
SH = SS[SS.setting == 'single']
shared = set.intersection(*[set(SH[SH.dataset == d].feature)
                           for d in SH.dataset.unique() if '_GK_' not in d])
fw = SH[(SH.dataset == 'clsA_FWD_single') & SH.feature.isin(shared)]
de = SH[(SH.dataset == 'clsA_DEF_single') & SH.feature.isin(shared)]
ck('shared outfield candidates 87-88; FWD median eta2 0.0258 vs DEF 0.0048',
   87 <= len(shared) <= 88 and abs(fw.eta2.median() - 0.0258) < 0.0005
   and abs(de.eta2.median() - 0.0048) < 0.0005 and has('0.0258', '0.0048'),
   'n=%d  %.4f / %.4f' % (len(shared), fw.eta2.median(), de.eta2.median()))
#  per-criterion flags live in s15_measures, on the same shared-candidate restriction
_fw15 = T15[(T15.dataset == 'clsA_FWD_single') & T15.feature.isin(shared)]
_de15 = T15[(T15.dataset == 'clsA_DEF_single') & T15.feature.isin(shared)]
fwp = [100 * _fw15[c].mean() for c in ['c_eta2', 'c_rho', 'c_cliff']]
dep = [100 * _de15[c].mean() for c in ['c_eta2', 'c_rho', 'c_cliff']]
ck('FWD per-criterion on SHARED 69.0/63.2/79.3 vs DEF 34.5/29.9/50.6',
   all(abs(a - b) < 0.1 for a, b in zip(fwp, [69.0, 63.2, 79.3]))
   and all(abs(a - b) < 0.1 for a, b in zip(dep, [34.5, 29.9, 50.6]))
   and has('69.0%', '63.2%', '79.3%', '34.5%', '29.9%', '50.6%'),
   '%.1f/%.1f/%.1f  %.1f/%.1f/%.1f' % tuple(fwp + dep))
_full_fw = [100 * T15[(T15.dataset == 'clsA_FWD_single')][c].mean()
            for c in ['c_eta2', 'c_rho', 'c_cliff']]
_full_de = [100 * T15[(T15.dataset == 'clsA_DEF_single')][c].mean()
            for c in ['c_eta2', 'c_rho', 'c_cliff']]
ck('full-set rates 70.3/64.8/80.2 vs 33.3/29.0/49.5, labelled as the full set',
   all(abs(a - b) < 0.1 for a, b in zip(_full_fw, [70.3, 64.8, 80.2]))
   and all(abs(a - b) < 0.1 for a, b in zip(_full_de, [33.3, 29.0, 49.5]))
   and has("full* screened set"),
   '%.1f/%.1f/%.1f  %.1f/%.1f/%.1f' % tuple(_full_fw + _full_de))
ck('FWD 398 rows vs DEF 653 (fewer rows, larger effects)',
   has('398', '653'))
pdv = VB[VB.block6 == 'professional development']
ck('within-player variance (multi-season): prof devel 45.0% vs raw 22.2%',
   abs(100 * pdm.feat_within_var.median() - 45.0) < 0.6
   and abs(100 * rwm.feat_within_var.median() - 22.2) < 0.6
   and has('45.0%', '22.2%') and has('both medians over the eight multi-season datasets'),
   '%.1f / %.1f' % (100 * pdm.feat_within_var.median(),
                    100 * rwm.feat_within_var.median()))
va = VB[(VB.version == 'clsA') & (VB.block6 == 'professional development')]
vr = VB[(VB.version == 'clsA') & (VB.block6 == 'raw professional')]
vb_ = VB[(VB.version == 'clsB') & (VB.block6 == 'professional development')]
vbr = VB[(VB.version == 'clsB') & (VB.block6 == 'raw professional')]
ck('player-collapse ratio A: 2.14 (prof devel) vs 1.47 (raw); B: 1.32 vs 1.27',
   abs(va.eta2_c.median() / va.eta2.median() - 2.14) < 0.03
   and abs(vr.eta2_c.median() / vr.eta2.median() - 1.47) < 0.03
   and abs(vb_.eta2_c.median() / vb_.eta2.median() - 1.32) < 0.03
   and abs(vbr.eta2_c.median() / vbr.eta2.median() - 1.27) < 0.03
   and has('2.14', '1.47', '1.32', '1.27'),
   '%.2f %.2f %.2f %.2f' % (va.eta2_c.median() / va.eta2.median(),
                            vr.eta2_c.median() / vr.eta2.median(),
                            vb_.eta2_c.median() / vb_.eta2.median(),
                            vbr.eta2_c.median() / vbr.eta2.median()))
ck('variance test labelled a DIAGNOSTIC, not a proposal',
   'a diagnostic, not a proposal' in ' '.join(NORM.split()).lower())
ck('professional development retained at 11% at the adopted configuration',
   abs(100 * g(15)['fin_professional development'].sum()
       / g(15)['tot_professional development'].sum() - 11.2) < 0.6 and has('11%'))

# ----------------------------------------------------------------- 11. market value
print('\n11. MARKET VALUE: CONSTRUCT OVERLAP, NOT LEAKAGE')
MV = SS[SS.feature.isin(['mv_end_eur', 'mv_start_eur'])]
ck('mv eta2 range 0.044 to 0.479 (multi 0.247-0.479), rho 0.719, cliff 0.951',
   abs(MV.eta2.min() - 0.044) < 0.002 and abs(MV.eta2.max() - 0.479) < 0.002
   and abs(MV[MV.setting == 'multi'].eta2.min() - 0.247) < 0.002
   and abs(MV.rho.abs().max() - 0.719) < 0.002
   and abs(MV.max_cliff.abs().max() - 0.951) < 0.002
   and has('0.044', '0.479', '0.719', '0.951', '0.247'),
   '%.3f-%.3f  %.3f  %.3f' % (MV.eta2.min(), MV.eta2.max(),
                              MV.rho.abs().max(), MV.max_cliff.abs().max()))
ck('mv selected in all 16 datasets; economic information 32/32',
   int(MV.selected.sum()) == 32 and g(15)['fin_economic information'].sum() == 32
   and has('all 16 datasets'))
S8 = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                  'stage_01_data_construction', 'scripts', 's08_classification_b.py')
src = open(S8, encoding='utf-8').read().splitlines() if os.path.exists(S8) else []
ck('s08 exists and defines the outcome window as ys[5:10] / ys[H:H+5]',
   any('ys[5:10]' in l for l in src) and any('ys[H:H + 5]' in l or 'ys[H:H+5]' in l for l in src)
   and has('ys[5:10]', 'ys[H:H+5]'))
wl = [i + 1 for i, l in enumerate(src) if "'window_first': win[0]" in l]
ck('document cites the correct s08 line numbers for the window',
   len(wl) == 2 and ('s08_classification_b.py:%d, %d' % (wl[0], wl[1])) in NORM,
   'lines %s' % wl)
ck('temporal-validity claim stated AND scoped to the inputs actually verified',
   has('No temporal leakage was found in the inputs that were checked')
   and has('disjoint and ordered')
   and 'What this verification does not cover' in NORM
   and has('was **not** audited'))
ck('the eight market-value-derived candidates are named',
   has('mv_end_eur', 'mv_start_eur', 'F041', 'F042', 'A1_mv_vs_peak', 'A2_mv_log_change',
       'A3_mv_log_slope', 'A4_seasons_since_peak') and has('**eight**'))
ck('construct overlap and criterion overlap both named',
   has('Construct overlap') and has('Criterion overlap'))
ck('311 single-criterion Elite, 151 (48.6%) market value alone',
   has('**311**', '**151 (48.6%)**'))
ck('market-value inputs RETAINED as approved',
   has('are **retained**, as approved') and has('requires no change'))
ck('A1-A4 named with ordinary associations 0.010-0.104',
   has('A1_mv_vs_peak', 'A2_mv_log_change', 'A3_mv_log_slope', 'A4_seasons_since_peak')
   and has('0.010'))
MVP = pd.read_csv(os.path.join(EV, 's21_mv_provenance.csv'))
ck('mv provenance measured: 8 distinct columns, 96 cells, no slot beyond the input panel',
   MVP.column.nunique() == 8 and len(MVP) == 96
   and hasf('**eight** market-value-derived columns')
   and hasf('no candidate in any of the 16 registries references a slot beyond the input panel'),
   '%d columns / %d cells' % (MVP.column.nunique(), len(MVP)))

# ----------------------------------------------------------------- 12. final dimensions
print('\n12. FINAL DIMENSIONS TABLE')
bad = []
for _, r in g(15).iterrows():
    row = '| %s | %d | %d | %d | %d | **%d** | %d | %d |' % (
        r.dataset, r.cand_total, r.cand_rel, r.cand_final, r.col_rel, r.col_final,
        r.col_numeric_final, r.col_ind_final)
    if row not in NORM:
        bad.append(r.dataset)
ck('every dataset row matches the measurement', not bad, str(bad))
ck('totals row 1692 / 925 / 796 / 971 / 838 / 787 / 51',
   has('| **1692** | **925** | **796** | **971** | **838** | **787** | **51** |'))
ck('12 parked (4 coverage, 8 constant)',
   g(15).parked.sum() == 12
   and '12 feature-cells' in _flat and '4 for coverage, 8 constant' in _flat)
ck('final dimensions range 22 to 82',
   g(15).col_final.min() == 22 and g(15).col_final.max() == 82 and has('22 to 82'))

# ----------------------------------------------------------------- 13. historical inventory
print('\n13. HISTORICAL OPERATORS')
OPS = ['vs_mean_prior', 'vs_prev', 'vs_peak', 'slope']


def oper(c):
    b = c.split('_', 1)[1] if '_' in c else c
    for o in OPS:
        if b.endswith('_' + o):
            return o
    return 'level'


ck('408 historical candidates offered across the 8 multi-season datasets',
   len(H12) == 408 and has('408 historical candidates'))
ck('312 of them are professional development',
   g(15)['tot_professional development'].sum() == 312 and has('312 are professional'))
B12 = H12[H12.block == 'B']
EXP_OP = {'slope': (80, 10, 15, 25, 36), 'vs_peak': (82, 5, 10, 15, 30),
          'vs_mean_prior': (70, 6, 9, 12, 25), 'vs_prev': (80, 0, 1, 3, 11)}
for o, (off, v0, v15, v30, v50) in EXP_OP.items():
    sel = [int((S18[(S18.pct == p) & (S18.block6 == 'professional development')]
                .feature.map(oper) == o).sum()) for p in [0, 15, 30, 50]]
    ck('   %-14s offered %d -> %d/%d/%d/%d' % (o, off, v0, v15, v30, v50),
       int((B12.feature.map(oper) == o).sum()) == off
       and sel == [v0, v15, v30, v50],
       'offered %d, %s' % (int((B12.feature.map(oper) == o).sum()), sel))
ck('vs_prev is the weakest at EVERY rung of the ladder',
   all(int((S18[(S18.pct == p) & (S18.block6 == 'professional development')]
            .feature.map(oper) == 'vs_prev').sum())
       == min(int((S18[(S18.pct == p) & (S18.block6 == 'professional development')]
                   .feature.map(oper) == o).sum()) for o in OPS)
       for p in [0, 15, 30, 50])
   and has('does not rescue it'))
pd15 = S18[(S18.pct == 15) & (S18.block6 == 'professional development')]
ck('35 professional-development columns span 25 distinct raw metrics',
   len(pd15) == 35
   and pd15.feature.map(lambda c: c.split('_', 1)[1].rsplit('_', 1)[0]).nunique() == 25
   and has('25 distinct raw metrics'),
   '%d cols / %d metrics'
   % (len(pd15), pd15.feature.map(lambda c: c.split('_', 1)[1].rsplit('_', 1)[0]).nunique()))
_flat2 = ' '.join(NORM.split())
ck('single-season datasets contain no historical features by construction',
   all(S18[(S18.pct == 15) & (S18.dataset == d)
           & S18.block6.isin(['professional development', 'economic development',
                              'other historical'])].empty
       for d in S18.dataset.unique() if d.endswith('single'))
   and 'no historical features by construction' in _flat2)

# ----------------------------------------------------------------- 14. fast pruner equivalence
print('\n14. FAST PRUNER EQUIVALENCE (exactness of s05b)')
store = dict(np.load(os.path.join(EV, 's13_rmatrix.npz')))
for v, p, s in [('clsA', 'MID', 'single'), ('clsB', 'FWD', 'multi'), ('clsA', 'GK', 'multi')]:
    key = C.tag(v, p, s)
    S = C.dataset_stats(v, p, s, 0, 0)
    X, y, pid = S['X'], S['y'], S['pid']
    cov = dict(S['coverage'])
    rel = [c for i, c in enumerate(S['used'])
           if C.passes(S['obs'][i], 0.0085, 0.085, 0.12495)[0]]
    slow, sdrop = C.redundancy(S['d'], rel, X, y, cov,
                               lambda m, pid=pid: pd.unique(pid[m]).size)
    fast, fdrop = FP.redundancy_fast(rel, X, y, cov, store[key], list(S['used']))
    ck('   %s identical (%d kept, %d dropped)' % (key, len(fast), len(fdrop)),
       sorted(slow) == sorted(fast) and len(sdrop) == len(fdrop)
       and sorted(x['dropped'] for x in sdrop) == sorted(x['dropped'] for x in fdrop))

# ----------------------------------------------------------------- 15. scope boundary
print('\n15. SCOPE BOUNDARY')
SD = os.path.join(HERE, 'scripts')
files = sorted(f for f in os.listdir(SD) if f.endswith('.py'))
#  Scan CODE IDENTIFIERS ONLY. A banned name inside a string or a comment is prose -- these
#  verification scripts necessarily quote the very names they forbid, and s09 explains in its
#  docstring why Boruta was excluded. Using tokenize makes the check self-immune.
import tokenize
BANNED = {'sklearn', 'cross_val', 'cross_validate', 'KFold', 'StratifiedKFold',
          'train_test_split', 'resample', 'SMOTE', 'Boruta', 'RFE', 'SelectKBest',
          'SimpleImputer', 'KNNImputer', 'StandardScaler', 'MinMaxScaler',
          'RandomForestClassifier', 'LogisticRegression', 'fit', 'predict',
          'fit_transform', 'fit_predict'}
hits = []
for f in files:
    with open(os.path.join(SD, f), 'rb') as fh:
        try:
            for tok in tokenize.tokenize(fh.readline):
                if tok.type == tokenize.NAME and tok.string in BANNED:
                    hits.append('%s:%d:%s' % (f, tok.start[0], tok.string))
        except tokenize.TokenError:
            hits.append('%s:unparsable' % f)
ck('no estimator / resampling / imputation / scaling call in any script',
   not hits, '%d scripts scanned; %s' % (len(files), hits[:4] if hits else 'no hits'))
loaders = [f for f in files if 'read_parquet' in open(os.path.join(SD, f), encoding='utf-8').read()]
nodev = [f for f in loaders
         if "eq('development')" not in open(os.path.join(SD, f), encoding='utf-8').read()
         and 'development' not in open(os.path.join(SD, f), encoding='utf-8').read()]
ck('every parquet loader filters to the development split',
   not nodev, '%d loaders, offenders %s' % (len(loaders), nodev))
ck('nesting discipline stated (refit inside each CV fold)',
   has('inside each cross-validation fold'))
ck('no stray %% format artefacts in the document', '%%' not in TXT)
ck('no forbidden element claimed (fixed count / position thresholds / quotas)',
   has('No fixed count, percentage, quota, budget, position-specific'))
ck('14 limitations present',
   all(('\n%d. ' % i) in NORM for i in range(1, 15)))

# ----------------------------------------------------------------- 16. approved corrections
print('\n16. THE APPROVED DOCUMENTATION CORRECTIONS')
C21 = pd.read_csv(os.path.join(EV, 's21_omega_bias.csv'))
ck('1. eta2 is a decomposition of the FEATURE, not of class membership',
   hasf("share of **the feature's own** variance")
   and hasf('It is **not** the share of class-membership variance explained by the feature')
   and not re.search(r'explains 1% of the variance in class membership', FLAT))
ck('   descriptive estimation separated from ANOVA inference; old claim withdrawn',
   has('Descriptive effect-size estimation is not ANOVA inference')
   and has('No p-value is taken from the F statistic')
   and has('that claim is withdrawn'))
ck('2. 129 candidate removals vs 133 column removals, reconciled by 4 indicators',
   g(15).cand_rel.sum() - g(15).cand_final.sum() == 129
   and g(15).redundant.sum() == 133
   and has('133 - 4 = 129') and has('**129 candidate-variable removals**'))
ck('   the arithmetic holds at every rung (126-4=122, 145-4=141, 165-4=161)',
   all(g(p).cand_rel.sum() - g(p).cand_final.sum()
       == g(p).redundant.sum() - 4 for p in [0, 15, 30, 50])
   and has('126 - 4 = 122, 145 - 4 = 141, 165 - 4 = 161'))
_gk15 = g(15)[g(15).dataset.isin(SMALL)]
_ot15 = g(15)[~g(15).dataset.isin(SMALL)]
ck('3. GK null labelled P(pass | uninformative), separated from the 29.9% estimated FDP',
   abs(fdp(_gk15, 'null_fin', 'obs_fin') - 29.9) < 0.1
   and abs(fdp(_ot15, 'null_fin', 'obs_fin') - 6.1) < 0.1
   and has('**29.9%**') and has('P(pass \\| the\nfeature is uninformative)')
   and has('**It is not the proportion of the 123 retained goalkeeper columns that is\nnoise.**'),
   'GK fdp %.1f, outfield %.1f' % (fdp(_gk15, 'null_fin', 'obs_fin'),
                                   fdp(_ot15, 'null_fin', 'obs_fin')))
ck('   GK observed pass rates 57.1 / 61.6 / 66.2 / 75.3 quoted',
   all(abs(wn(g(p)[g(p).dataset.isin(SMALL)], 'obs_fin') - e) < 0.1
       for p, e in [(0, 57.1), (15, 61.6), (30, 66.2), (50, 75.3)])
   and has('57.1%', '61.6%', '66.2%', '75.3%'))
_pdm = SS[(SS.block6 == 'professional development') & (SS.setting == 'multi')]
ck('4. professional-development median max|delta| 0.097 EXCEEDS the 50% threshold 0.0735',
   _pdm.max_cliff.abs().median() > 0.0735
   and has('**0.097 exceeds the 50% threshold of 0.0735**')
   and not has('all below every\nthreshold on the ladder'),
   'median %.4f vs 0.0735' % _pdm.max_cliff.abs().median())
ck('   per-rung criterion pass rates for the category are stated',
   has('8.7%', '4.8%', '28.5%', '7.7%') and has('25.0%', '33.0%', '65.7%', '39.1%'))
ck('5. the category table is split into the two units; other-context 81/85/87/95',
   has('| other current-season context | 172 | 81 (47%) | 85 (49%) | 87 (51%) | 95 (55%) |')
   and has('**Candidate variables retained, after redundancy**')
   and has('**Feature columns retained, after redundancy**'))
ck('   the two tables differ only in that row, by the indicator expansion',
   has('Only the `other current-season context` row differs between the two tables'))
ck('6. the permutation-stage approximation is disclosed beside the null tables',
   NORM.index('One approximation, and it is confined to the "complete" null columns')
   < NORM.index('### 2.4 Information retained')
   and has('10 of the 133 decisions') and has('The relevance-stage null columns are exact'))
ck('   the observed-minus-null difference is renamed a pass-rate gap',
   has('| **pass-rate gap** |') and has('observed-minus-null pass-rate gap')
   and 'excess over null' not in NORM)
ck('   the FDP is labelled assumption-dependent wherever it is quoted',
   NORM.count('assumption-dependent') >= 4)
ck('7. eta2 - omega2 gap is ~2/n and LARGEST in the smallest dataset (0.0182)',
   abs(C21[C21.dataset == 'clsA_GK_single'].med.iloc[0] - 0.0182) < 0.0002
   and abs(C21[C21.dataset == 'clsA_DEF_multi'].med.iloc[0] - 0.0010) < 0.0002
   and C21.med.idxmax() == C21.rows.idxmin()
   and has('**0.0182**', '0.0010') and hasf('That is backwards')
   #  the old claim may appear ONLY inside the quotation that withdraws it
   and FLAT.count('differ by a term below 0.002 in the smallest dataset') == 1
   and hasf('An earlier draft said the two "differ by a term below 0.002 in the smallest '
            'dataset." That is backwards'),
   'GK %.4f vs DEF_multi %.4f' % (C21[C21.dataset == 'clsA_GK_single'].med.iloc[0],
                                  C21[C21.dataset == 'clsA_DEF_multi'].med.iloc[0]))
ck('   omega2 substitution would move 35 of 1,652 selections; procedure unchanged',
   int(C21.flips.sum()) == 35 and has('35 of 1,652 selections')
   and has('eta^2 is retained for the numeric criterion'.replace('eta^2', 'η²')),
   '%d flips' % int(C21.flips.sum()))
ck('8. market-value conclusion scoped; what it does not cover is stated',
   has('What this verification does not cover')
   and has('does not amount to\na leakage audit'))
ck('9. nothing was removed: ladder, literature, measures, rules, limitations all present',
   all(h in NORM for h in ['## 1. Literature-based starting point',
                           '## 2. Threshold sensitivity analysis',
                           '### 2.4 Information retained against susceptibility to chance',
                           '## 3. Justification for the adopted 15% relaxation',
                           '## 4. The consolidated selection-methodology investigation',
                           '### 4.1 Why these three association measures, and not others',
                           '### 4.3 The decision rule', '## 5. The specified procedure',
                           '## 8. Limitations to acknowledge', '## 9. Supporting literature'])
   and len(re.findall(r'^- \*\*[A-Z]', NORM, re.M)) >= 20)
ck('10. the step-1 threshold inconsistency found by the freeze is recorded',
   has('A correction the freeze exposed'))

print('\n' + '=' * 108)
print('   %d checks, %d passed, %d FAILED' % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
if FAIL:
    print('\n   FAILURES:')
    for f in FAIL:
        print('      - %s' % f)
print('=' * 108)
sys.exit(1 if FAIL else 0)
