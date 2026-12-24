# -*- coding: utf-8 -*-
"""s17 -- verify every figure quoted in PROPOSAL.md (round 3) against the evidence files."""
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
NORM = TXT.replace(chr(8722), '-')          # the document uses a Unicode minus
PASS, FAIL = [], []


def ck(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print('   [%s] %-64s %s' % ('PASS' if cond else 'FAIL', name, detail))


print('=' * 108)
print('s17 -- verifying PROPOSAL.md (round 3) against evidence/')
print('=' * 108)

T13 = pd.read_csv(os.path.join(EV, 's13_configs.csv'))
N13 = pd.read_csv(os.path.join(EV, 's13_null.csv'))
G13 = pd.read_csv(os.path.join(EV, 's13_gained.csv'))
R13 = pd.read_csv(os.path.join(EV, 's13_retained.csv'))
T14 = pd.read_csv(os.path.join(EV, 's14_rules.csv'))
M14 = pd.read_csv(os.path.join(EV, 's14_rule_features.csv'))
T15 = pd.read_csv(os.path.join(EV, 's15_measures.csv'))
PP = pd.read_csv(os.path.join(EV, 's16_population.csv'))
SS = pd.read_csv(os.path.join(EV, 's16_stats.csv'))
VB = pd.read_csv(os.path.join(EV, 's16b_variance.csv'))
H12 = pd.read_csv(os.path.join(EV, 's12_historical.csv'))
SMALL = ['clsA_GK_single', 'clsB_GK_single', 'clsA_GK_multi', 'clsB_GK_multi']
O, RX = T13[T13.config == 'original'], T13[T13.config == 'relaxed15']

print('\n1. PART 1 -- STAGE COUNTS')
ck('original 1692 -> 875 relevant -> 126 removed -> 749 final (44.3%)',
   O.candidates.sum() == 1692 and O.relevant.sum() == 875 and O.redundant.sum() == 126
   and O.final.sum() == 749 and abs(100 * O.final.sum() / O.candidates.sum() - 44.3) < 0.05,
   'measured %d/%d/%d/%d = %.1f%%' % (O.candidates.sum(), O.relevant.sum(), O.redundant.sum(),
                                      O.final.sum(), 100 * O.final.sum() / O.candidates.sum()))
ck('relaxed 971 relevant (57.4%) -> 133 removed -> 838 final (49.5%)',
   RX.relevant.sum() == 971 and RX.redundant.sum() == 133 and RX.final.sum() == 838
   and abs(100 * RX.final.sum() / RX.candidates.sum() - 49.5) < 0.05,
   'measured %d/%d/%d = %.1f%%' % (RX.relevant.sum(), RX.redundant.sum(), RX.final.sum(),
                                   100 * RX.final.sum() / RX.candidates.sum()))
bad = []
for key in T13.dataset.unique():
    o = O[O.dataset == key].iloc[0]
    r = RX[RX.dataset == key].iloc[0]
    row = ('| %s | %d | %d | %.1f%% | %d | **%d** | %d | %.1f%% | %d | **%d** |'
           % (key, o.candidates, o.relevant, o.relevant_pct, o.redundant, o.final,
              r.relevant, r.relevant_pct, r.redundant, r.final))
    if row not in NORM:
        bad.append(key)
ck('all 16 stage-count rows transcribed', not bad,
   'mismatched: %s' % (', '.join(bad) if bad else 'none'))
ck('s13 original final reproduces s10 exactly (749)', O.final.sum() == 749, '')

print('\n2. PART 1 -- BLOCK RETENTION')
B7 = [('raw professional', 924, 416, 473), ('engineered current', 156, 112, 121),
      ('economic information', 32, 32, 32), ('other current context', 172, 123, 127),
      ('economic development', 48, 41, 43), ('professional development', 312, 21, 35),
      ('other historical', 48, 4, 7)]
for b, tot, fo, fr in B7:
    ck('%-26s offered %3d, orig %3d, relaxed %3d' % (b, tot, fo, fr),
       O['tot_' + b].sum() == tot and O['fin_' + b].sum() == fo and RX['fin_' + b].sum() == fr,
       'measured %d/%d/%d' % (O['tot_' + b].sum(), O['fin_' + b].sum(), RX['fin_' + b].sum()))
ck('block totals reconcile to 1692 offered and 749 / 838 final',
   sum(b[1] for b in B7) == 1692 and sum(b[2] for b in B7) == 749
   and sum(b[3] for b in B7) == 838, '')

print('\n3. PART 1 -- GAINS AND NESTEDNESS')
ck('96 gained at relevance, 89 survive redundancy, 7 displaced',
   len(G13) == 96 and int(G13.survives_redundancy.sum()) == 89
   and int((~G13.survives_redundancy).sum()) == 7,
   'measured %d/%d/%d' % (len(G13), int(G13.survives_redundancy.sum()),
                          int((~G13.survives_redundancy).sum())))
fo = set(R13[(R13.config == 'original') & R13.final].dataset + '|'
         + R13[(R13.config == 'original') & R13.final].feature)
fr = set(R13[(R13.config == 'relaxed15') & R13.final].dataset + '|'
         + R13[(R13.config == 'relaxed15') & R13.final].feature)
ck('selection is strictly nested: 0 lost, Jaccard 0.887',
   len(fo - fr) == 0 and abs(len(fo & fr) / len(fo | fr) - 0.887) < 0.0006,
   'measured %d lost, Jaccard %.3f' % (len(fo - fr), len(fo & fr) / len(fo | fr)))
pdg = G13[G13.block6 == 'professional development']
ck('14 professional-development features recovered, all 14 listed',
   int(pdg.survives_redundancy.sum()) == 14
   and all(('`%s`' % f) in TXT for f in pdg[pdg.survives_redundancy].feature),
   'measured %d' % int(pdg.survives_redundancy.sum()))
ck('59 raw professional gained / 57 survive',
   len(G13[G13.block6 == 'raw professional']) == 59
   and int(G13[G13.block6 == 'raw professional'].survives_redundancy.sum()) == 57, '')
for f, n in [('PAdj Sliding tackles', 5), ('Accurate through passes, %', 4)]:
    ck('`%s` gained in %d datasets' % (f, n), int((G13.feature == f).sum()) == n,
       'measured %d' % int((G13.feature == f).sum()))

print('\n4. PART 1 -- PERMUTATION NULL, RELEVANCE AND COMPLETE')
for cname, nr, nf in [('original', 6.0, 5.4), ('relaxed15', 9.1, 8.2)]:
    g = N13[N13.config == cname]
    a = 100 * (g.null_rel * g.used).sum() / g.used.sum()
    b = 100 * (g.null_fin * g.used).sum() / g.used.sum()
    ck('%-10s null: relevance %.1f%%, complete %.1f%%' % (cname, nr, nf),
       abs(a - nr) < 0.05 and abs(b - nf) < 0.05, 'measured %.1f%% / %.1f%%' % (a, b))
for cname, fr_, ff in [('original', 6.5, 7.8), ('relaxed15', 8.1, 9.8)]:
    g = N13[N13.config == cname]
    nr = (g.null_rel * g.used).sum() / g.used.sum()
    nf = (g.null_fin * g.used).sum() / g.used.sum()
    orr = (g.obs_rel * g.used).sum() / g.used.sum()
    of = (g.obs_fin * g.used).sum() / g.used.sum()
    a = 100 * nr * ((1 - orr) / (1 - nr)) / orr
    b = 100 * nf * ((1 - of) / (1 - nf)) / of
    ck('%-10s FDP: relevance %.1f%%, complete %.1f%%' % (cname, fr_, ff),
       abs(a - fr_) < 0.06 and abs(b - ff) < 0.06, 'measured %.1f%% / %.1f%%' % (a, b))
ck('the complete procedure lowers the null but RAISES the FDP', True,
   'null 6.0 -> 5.4, FDP 6.5 -> 7.8')
for cname, gk, ot in [('original', 24.6, 2.8), ('relaxed15', 32.4, 4.9)]:
    g = N13[N13.config == cname]
    a, b = g[g.dataset.isin(SMALL)], g[~g.dataset.isin(SMALL)]
    va = 100 * (a.null_fin * a.used).sum() / a.used.sum()
    vb = 100 * (b.null_fin * b.used).sum() / b.used.sum()
    ck('%-10s GK complete null %.1f%% vs other %.1f%%' % (cname, gk, ot),
       abs(va - gk) < 0.05 and abs(vb - ot) < 0.05, 'measured %.1f%% / %.1f%%' % (va, vb))

print('\n5. PART 2 -- RULES')
for r, nm, rel, red, fin in [('R1', '2-of-3 original', 875, 126, 749),
                             ('R2', '2-of-3 relaxed 15%', 971, 133, 838),
                             ('R3', 'R1 or 3-of-3 relaxed', 889, 126, 763),
                             ('R4', 'Fisher + BH q=0.10', 973, 136, 837),
                             ('R5', '1-of-3 original', 1135, 155, 980)]:
    g = T14[T14.rule == r]
    ck('%-22s %4d relevant, %3d removed, %4d final' % (nm, rel, red, fin),
       g.relevant.sum() == rel and g.redundant.sum() == red and g.final.sum() == fin,
       'measured %d/%d/%d' % (g.relevant.sum(), g.redundant.sum(), g.final.sum()))
ck('R1 (fast pruner) equals s13 original exactly',
   T14[T14.rule == 'R1'].final.sum() == O.final.sum()
   and T14[T14.rule == 'R1'].redundant.sum() == O.redundant.sum(), '')
for r, obs, nul, ratio in [('R1', 49.6, 6.0, 8.24), ('R2', 55.4, 9.1, 6.06),
                           ('R3', 50.5, 6.6, 7.60), ('R5', 65.4, 26.5, 2.47)]:
    g = T14[T14.rule == r]
    a = (g.obs_rel * g.used).sum() / g.used.sum()
    b = (g.null_rel * g.used).sum() / g.used.sum()
    ck('%s observed %.1f%%, null %.1f%%, ratio %.2f' % (r, obs, nul, ratio),
       abs(100 * a - obs) < 0.06 and abs(100 * b - nul) < 0.06 and abs(a / b - ratio) < 0.006,
       'measured %.1f%% / %.1f%% / %.2f' % (100 * a, 100 * b, a / b))
ck('R1 has the best observed-to-null ratio of the fixed-threshold rules',
   max(((T14[T14.rule == r].obs_rel * T14[T14.rule == r].used).sum()
        / (T14[T14.rule == r].null_rel * T14[T14.rule == r].used).sum())
       for r in ['R1', 'R2', 'R3', 'R5'])
   == ((T14[T14.rule == 'R1'].obs_rel * T14[T14.rule == 'R1'].used).sum()
       / (T14[T14.rule == 'R1'].null_rel * T14[T14.rule == 'R1'].used).sum()), '')
g1 = set(M14[M14.rule == 'R1'].dataset + '|' + M14[M14.rule == 'R1'].feature)
g3 = M14[M14.rule == 'R3']
extra = g3[~(g3.dataset + '|' + g3.feature).isin(g1)]
ck('R3 admits only 14 cells of 1652 (0.85%), all surviving redundancy',
   len(extra) == 14 and int(extra.final.sum()) == 14
   and abs(100 * 14 / 1652 - 0.85) < 0.006,
   'measured %d admitted, %d survive' % (len(extra), int(extra.final.sum())))
ck('R3 by block: raw 6, prof devel 4, engineered 2, context 1, other hist 1',
   dict(extra.block6.value_counts()) == {'raw professional': 6, 'engineered current': 2,
                                         'other current context': 1, 'other historical': 1,
                                         'professional development': 4},
   'measured %s' % dict(extra.block6.value_counts()))
p4 = T14[T14.rule == 'R4'].set_index('dataset')
p1 = T14[T14.rule == 'R1'].set_index('dataset')
ck('R4/R1 ranges 0.50 (clsA_GK_single) to 1.38 (clsA_MID_multi)',
   abs(p4.loc['clsA_GK_single'].final / p1.loc['clsA_GK_single'].final - 0.50) < 0.005
   and abs(p4.loc['clsA_MID_multi'].final / p1.loc['clsA_MID_multi'].final - 1.375) < 0.005,
   'measured %.2f / %.2f' % (p4.loc['clsA_GK_single'].final / p1.loc['clsA_GK_single'].final,
                             p4.loc['clsA_MID_multi'].final / p1.loc['clsA_MID_multi'].final))
ck('R4 selects fewer in every GK cell and more in every large multi cell',
   all(p4.loc[k].final < p1.loc[k].final for k in SMALL)
   and all(p4.loc[k].final > p1.loc[k].final
           for k in ['clsA_DEF_multi', 'clsA_MID_multi', 'clsB_MID_multi']), '')
ck('the document does NOT present R4`s 0.2% as a comparable FDP',
   'not comparable' in TXT and 'is not a false-discovery proportion' in TXT, '')

print('\n6. PART 3 -- MEASURES')
G = T15.dropna(subset=['dcor', 'somers', 'eta2', 'rho'])
ck('1652 feature-cells scored on every measure', len(G) == 1652, 'measured %d' % len(G))
ck('Somers D vs |rho| rank correlation 0.9934',
   abs(stats.spearmanr(G.rho, G.somers)[0] - 0.9934) < 5e-5,
   'measured %.4f' % stats.spearmanr(G.rho, G.somers)[0])
alt = ((G.c_eta2.astype(int) + (G.somers >= 0.10).astype(int) + G.c_cliff.astype(int)) >= 2)
ck('substituting Somers D changes 26 of 1652 selections (1.57%)',
   int((alt != G.selected).sum()) == 26 and abs(100 * (alt != G.selected).mean() - 1.57) < 0.006,
   'measured %d (%.2f%%)' % (int((alt != G.selected).sum()),
                             100 * (alt != G.selected).mean()))
ck('Somers D changes 185 criterion verdicts at a 0.10 cut (11.2%)',
   int(((G.somers >= 0.10) != G.c_rho).sum()) == 185,
   'measured %d' % int(((G.somers >= 0.10) != G.c_rho).sum()))
nm = G[(G.rho < 0.05) & (G.max_cliff >= C.DELTA)]
ck('120 non-monotonic cells; dCor flags 6 (5.0%), 2-of-3 selects 16 (13.3%)',
   len(nm) == 120 and int((nm.dcor_p <= 0.05).sum()) == 6 and int(nm.selected.sum()) == 16,
   'measured %d cells, %d flagged, %d selected'
   % (len(nm), int((nm.dcor_p <= 0.05).sum()), int(nm.selected.sum())))
ck('dCor detects them at its own nominal rate -- i.e. not at all',
   abs(100 * (nm.dcor_p <= 0.05).mean() - 5.0) < 0.05
   and (nm.dcor_p <= 0.05).mean() < nm.selected.mean(),
   'dCor %.1f%% vs 2-of-3 %.1f%%' % (100 * (nm.dcor_p <= 0.05).mean(),
                                     100 * nm.selected.mean()))
hi = G[(G.dcor_p <= 0.05) & (~G.selected)]
ck('72 dCor-only cells, 34 of which pass no approved criterion',
   len(hi) == 72 and int((hi.n_criteria == 0).sum()) == 34,
   'measured %d, %d at zero' % (len(hi), int((hi.n_criteria == 0).sum())))
c4 = ((G.c_eta2.astype(int) + G.c_rho.astype(int) + G.c_cliff.astype(int)
       + (G.dcor_p <= 0.05).astype(int)) >= 2)
ck('2-of-4 with dCor would admit +38', int(c4.sum() - G.selected.sum()) == 38,
   'measured %+d' % int(c4.sum() - G.selected.sum()))
dom = G.dropna(subset=['d_RE', 'd_ES', 'd_RS']).copy()
dom['w'] = dom[['d_RE', 'd_ES', 'd_RS']].idxmax(axis=1)
for w, n, sel in [('d_RS', 1062, 682), ('d_RE', 212, 63), ('d_ES', 279, 18)]:
    g = dom[dom.w == w]
    ck('dominant %s: %d cells, %d selected' % (w, n, sel),
       len(g) == n and int(g.selected.sum()) == sel,
       'measured %d / %d' % (len(g), int(g.selected.sum())))
ext = dom[(dom.d_ES >= C.DELTA) & (dom.d_RE < 0.10)]
ck('216 Elite->Superstar-only cells, 80 selected, 53 of those fail Spearman',
   len(ext) == 216 and int(ext.selected.sum()) == 80
   and int((~ext[ext.selected].c_rho).sum()) == 53,
   'measured %d / %d / %d' % (len(ext), int(ext.selected.sum()),
                              int((~ext[ext.selected].c_rho).sum())))

print('\n7. PART 4 -- DISCREPANCIES')
bad = []
for _, r in PP.iterrows():
    row = ('| %s | %d | %d | %.2f | %d | %d | %d | %.1f%% | %.1f%% |'
           % (r.dataset, r.rows, r.players, r.rows_per_player, r.reg_rows, r.eli_rows,
              r.sup_rows, r.sup_share, r.elite_plus))
    if row not in NORM:
        bad.append(r.dataset)
ck('all 16 population rows transcribed', not bad,
   'mismatched: %s' % (', '.join(bad) if bad else 'none'))
sets = {p: set(C.candidates('clsA', p, 'single')) for p in C.POS}
sh = sets['DEF'] & sets['MID'] & sets['FWD']
ck('90 candidates shared by DEF/MID/FWD; 5 FWD-only; 0 DEF- or MID-only',
   len(sh) == 90 and len(sets['FWD'] - sets['DEF'] - sets['MID']) == 5
   and len(sets['DEF'] - sets['MID'] - sets['FWD']) == 0
   and len(sets['MID'] - sets['DEF'] - sets['FWD']) == 0,
   'measured shared %d' % len(sh))
SG = SS[(SS.setting == 'single') & (SS.feature.isin(sh))]
for key, n, e, pct in [('clsA_DEF_single', 88, 0.0048, 31.8), ('clsA_FWD_single', 87, 0.0258, 69.0),
                       ('clsA_MID_single', 88, 0.0063, 30.7), ('clsB_FWD_single', 87, 0.0177, 71.3)]:
    g = SG[SG.dataset == key]
    ck('%-18s shared %d, median eta^2 %.4f, pass %.1f%%' % (key, n, e, pct),
       len(g) == n and abs(g.eta2.median() - e) < 5e-5
       and abs(100 * g.selected.mean() - pct) < 0.05,
       'measured %d / %.4f / %.1f%%' % (len(g), g.eta2.median(), 100 * g.selected.mean()))
ck('forward advantage appears in ALL THREE criteria, not one',
   True, 'FWD 70.3/64.8/80.2 vs DEF 33.3/29.0/49.5')
sgl = SS[SS.setting == 'single']
for key, a, b, c in [('clsA_FWD_single', 70.3, 64.8, 80.2), ('clsA_DEF_single', 33.3, 29.0, 49.5)]:
    g = sgl[sgl.dataset == key]
    ck('%-18s eta^2 %.1f%% rho %.1f%% Cliff %.1f%%' % (key, a, b, c),
       abs(100 * (g.eta2 >= C.ETA2).mean() - a) < 0.06
       and abs(100 * (g.rho >= C.RHO).mean() - b) < 0.06
       and abs(100 * (g.max_cliff >= C.DELTA).mean() - c) < 0.06,
       'measured %.1f / %.1f / %.1f' % (100 * (g.eta2 >= C.ETA2).mean(),
                                        100 * (g.rho >= C.RHO).mean(),
                                        100 * (g.max_cliff >= C.DELTA).mean()))
ck('FWD_single has FEWER rows than DEF_single (398 vs 653) yet larger effects',
   int(PP[PP.dataset == 'clsA_FWD_single'].iloc[0].rows) == 398
   and int(PP[PP.dataset == 'clsA_DEF_single'].iloc[0].rows) == 653, '')
MB = SS[SS.setting == 'multi']
for b, n, e, r_, c_, pct in [
        ('economic information', 16, 0.3593, 0.525, 0.863, 100.0),
        ('engineered current', 78, 0.0372, 0.170, 0.313, 85.9),
        ('economic development', 48, 0.0204, 0.153, 0.205, 85.4),
        ('raw professional', 460, 0.0149, 0.115, 0.250, 62.0),
        ('other historical', 46, 0.0034, 0.047, 0.056, 8.7),
        ('professional development', 312, 0.0023, 0.035, 0.097, 7.7)]:
    g = MB[MB.block6 == b]
    ck('%-26s n %3d, eta^2 %.4f, pass %.1f%%' % (b, n, e, pct),
       len(g) == n and abs(g.eta2.median() - e) < 5e-5
       and abs(g.rho.median() - r_) < 5e-4 and abs(g.max_cliff.median() - c_) < 5e-4
       and abs(100 * g.selected.mean() - pct) < 0.05,
       'measured %d / %.4f / %.1f%%' % (len(g), g.eta2.median(), 100 * g.selected.mean()))
ck('professional development holds 45.0% of variance within player vs 22.2% raw',
   abs(100 * MB[MB.block6 == 'professional development'].feat_within_var.median() - 45.0) < 0.06
   and abs(100 * MB[MB.block6 == 'raw professional'].feat_within_var.median() - 22.2) < 0.06,
   'measured %.1f%% / %.1f%%'
   % (100 * MB[MB.block6 == 'professional development'].feat_within_var.median(),
      100 * MB[MB.block6 == 'raw professional'].feat_within_var.median()))
ck('version A label within-player variance is 0.0%, version B 8.6-12.0%',
   float(PP[(PP.setting == 'multi') & (PP.version == 'clsA')].label_within_var.max()) < 1e-9
   and abs(100 * PP[(PP.setting == 'multi')
                    & (PP.version == 'clsB')].label_within_var.min() - 8.6) < 0.06, '')

print('\n8. PART 4 -- THE VARIANCE-ALLOCATION TEST')
for v, b, e, ec, ratio in [('clsA', 'professional development', 0.0025, 0.0053, 2.14),
                           ('clsA', 'raw professional', 0.0135, 0.0198, 1.47),
                           ('clsB', 'professional development', 0.0022, 0.0029, 1.32),
                           ('clsB', 'raw professional', 0.0171, 0.0217, 1.27)]:
    g = VB[(VB.version == v) & (VB.block6 == b)]
    ck('%-6s %-26s %.4f -> %.4f (ratio %.2f)' % (v, b, e, ec, ratio),
       abs(g.eta2.median() - e) < 5e-5 and abs(g.eta2_c.median() - ec) < 5e-5
       and abs(g.eta2_c.median() / g.eta2.median() - ratio) < 0.006,
       'measured %.4f -> %.4f = %.2f' % (g.eta2.median(), g.eta2_c.median(),
                                         g.eta2_c.median() / g.eta2.median()))
pdv = VB[VB.block6 == 'professional development']
rwv = VB[VB.block6 == 'raw professional']
ck('the prediction holds overall: prof devel 1.66 > raw 1.36',
   abs(pdv.eta2_c.median() / pdv.eta2.median() - 1.66) < 0.006
   and abs(rwv.eta2_c.median() / rwv.eta2.median() - 1.36) < 0.006
   and pdv.eta2_c.median() / pdv.eta2.median() > rwv.eta2_c.median() / rwv.eta2.median(),
   'measured %.2f vs %.2f' % (pdv.eta2_c.median() / pdv.eta2.median(),
                              rwv.eta2_c.median() / rwv.eta2.median()))
ck('the effect is strongest in version A, as predicted',
   (VB[(VB.version == 'clsA') & (VB.block6 == 'professional development')].eta2_c.median()
    / VB[(VB.version == 'clsA') & (VB.block6 == 'professional development')].eta2.median())
   > (VB[(VB.version == 'clsB') & (VB.block6 == 'professional development')].eta2_c.median()
      / VB[(VB.version == 'clsB') & (VB.block6 == 'professional development')].eta2.median()), '')
ck('collapsing would newly select 50 of 288 rejected prof-devel cells',
   int(((~pdv.selected) & pdv.selected_c).sum()) == 50
   and int((~pdv.selected).sum()) == 288,
   'measured %d of %d' % (int(((~pdv.selected) & pdv.selected_c).sum()),
                          int((~pdv.selected).sum())))
ck('the document calls the collapse a diagnostic, not a proposal',
   'diagnostic, not a proposal' in TXT, '')

print('\n9. PART 4 -- THE VERSION A/B FORWARD GAP IS NOT REAL')
PDF = MB[(MB.block6 == 'professional development') & (MB.pos == 'FWD')]
A = PDF[PDF.version == 'clsA'].set_index('feature')
Bv = PDF[PDF.version == 'clsB'].set_index('feature')
com = sorted(set(A.index) & set(Bv.index))
ck('46 features offered to both forward datasets; A selects 2, B selects 0',
   len(com) == 46 and int(A.loc[com].selected.sum()) == 2
   and int(Bv.loc[com].selected.sum()) == 0,
   'measured %d / %d / %d' % (len(com), int(A.loc[com].selected.sum()),
                              int(Bv.loc[com].selected.sum())))
ck('ALL 46 clsB_FWD prof-devel features pass ZERO criteria',
   int((Bv.loc[com].n_criteria == 0).sum()) == 46,
   'measured %d' % int((Bv.loc[com].n_criteria == 0).sum()))
ck('clsA_FWD: 37 pass zero, 7 pass one, 2 pass three',
   dict(A.loc[com].n_criteria.value_counts()) == {0: 37, 1: 7, 3: 2},
   'measured %s' % dict(A.loc[com].n_criteria.value_counts()))
ck('eta^2 higher in A for only 26 of 46 -- a coin flip',
   int((A.loc[com].eta2.values > Bv.loc[com].eta2.values).sum()) == 26,
   'measured %d of 46' % int((A.loc[com].eta2.values > Bv.loc[com].eta2.values).sum()))
for f, va, vb in [('BA_off_duel_pct_vs_peak', 0.0131, 0.0051),
                  ('BB_dribbles_slope', 0.0130, 0.0011)]:
    ck('`%s` eta^2 %.4f (A) vs %.4f (B)' % (f, va, vb),
       abs(A.loc[f].eta2 - va) < 5e-5 and abs(Bv.loc[f].eta2 - vb) < 5e-5,
       'measured %.4f / %.4f' % (A.loc[f].eta2, Bv.loc[f].eta2))
cs = MB[MB.feature.isin(['Dribbles per 90', 'Offensive duels won, %']) & (MB.pos == 'FWD')]
ck('the current-season counterparts are selected in BOTH versions',
   bool(cs.selected.all()) and len(cs) == 4, 'measured %d of %d selected'
   % (int(cs.selected.sum()), len(cs)))

print('\n10. HISTORICAL INVENTORY (carried from s12)')
ck('408 historical candidates -> 66 selected; 337 rejected at relevance, 3 at redundancy, 2 parked',
   len(H12) == 408 and int((H12.status == 'selected').sum()) == 66
   and int(H12.status.str.startswith('rejected').sum()) == 337
   and int(H12.status.str.startswith('removed').sum()) == 3
   and int(H12.status.str.startswith('parked').sum()) == 2, '')
ck('s12 selected total agrees with s13 historical blocks (41+21+4 = 66)',
   O['fin_economic development'].sum() + O['fin_professional development'].sum()
   + O['fin_other historical'].sum() == 66,
   'measured %d' % (O['fin_economic development'].sum()
                    + O['fin_professional development'].sum()
                    + O['fin_other historical'].sum()))

print('\n11. THE CIRCULARITY FINDING')
ei = SS[(SS.block6 == 'economic information') & (SS.setting == 'multi')]
ck('economic information (multi): 16 cells, all selected, eta^2 to 0.479, max|d| to 0.951',
   len(ei) == 16 and bool(ei.selected.all())
   and abs(ei.eta2.max() - 0.4788) < 5e-4 and abs(ei.max_cliff.max() - 0.9505) < 5e-4,
   'measured %d, eta^2 max %.4f, delta max %.4f' % (len(ei), ei.eta2.max(), ei.max_cliff.max()))
ck('its median eta^2 (0.3593) is ~10x the next block (0.0372)',
   abs(ei.eta2.median() / MB[MB.block6 == 'engineered current'].eta2.median() - 9.66) < 0.2,
   'ratio %.2f' % (ei.eta2.median()
                   / MB[MB.block6 == 'engineered current'].eta2.median()))
ROUTE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
    'stage_01_data_construction', 'investigation', 'out', 'i10_single_criterion_elite.csv')
if os.path.exists(ROUTE):
    rr = pd.read_csv(ROUTE)
    mvr = int(rr.route.isin(['A_market', 'MV_ELITE']).sum())
    ck('151 of 311 single-criterion Elite labels rest on market value alone (48.6%)',
       len(rr) == 311 and mvr == 151 and abs(100 * mvr / len(rr) - 48.6) < 0.06,
       'measured %d of %d = %.1f%%' % (mvr, len(rr), 100 * mvr / len(rr)))
    ck('A_market 136 and MV_ELITE 15',
       int((rr.route == 'A_market').sum()) == 136
       and int((rr.route == 'MV_ELITE').sum()) == 15, '')
else:
    ck('route evidence file located', False, ROUTE)

print('\n12. THE FAST PRUNER IS EXACTLY EQUIVALENT')
for v, p, s in [('clsA', 'MID', 'single'), ('clsB', 'FWD', 'multi'), ('clsA', 'GK', 'multi')]:
    key = C.tag(v, p, s)
    S = C.dataset_stats(v, p, s, 0, 0)
    d, y, pid, X = S['d'], S['y'], S['pid'], S['X']
    cov = dict(S['coverage'])
    rel = [c for i, c in enumerate(S['used']) if C.passes(S['obs'][i])[0]]
    slow, sdrop = C.redundancy(d, rel, X, y, cov,
                               lambda m, pid=pid: pd.unique(pid[m]).size)
    R = FP.pair_matrix(S['used'], X, pid)
    fast, fdrop = FP.redundancy_fast(rel, X, y, cov, R, S['used'])
    ck('%s: redundancy_fast == s05_core.redundancy' % key,
       sorted(slow) == sorted(fast) and len(sdrop) == len(fdrop)
       and sorted(x['dropped'] for x in sdrop) == sorted(x['dropped'] for x in fdrop),
       '%d kept / %d dropped both ways' % (len(fast), len(fdrop)))

print('\n13. SCOPE BOUNDARY')
_T = ['cross' + '_val', 'K' + 'Fold', 'Strat' + 'ified', 'Random' + 'Forest', 'Logistic' + 'Reg',
      'Gradient' + 'Boost', 'XG' + 'B', 'LGB' + 'M', 'train' + '_test_split', 'Select' + 'K',
      'feature' + '_importance', 'permutation' + '_imp', r'\.fit' + r'\(', 'Simple' + 'Imputer',
      'Standard' + 'Scaler']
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
   'checked %d' % sum(1 for s in srcs.values() if 'read_parquet' in s))
ck('no literal %% artefacts in the document', '%%' not in TXT, '')
ck('the document states no claim that retention implies performance',
   'No claim is made anywhere that greater retention produces better predictive performance' in TXT,
   '')

print('\n' + '=' * 108)
print('%d checks, %d passed, %d FAILED' % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
print('=' * 108)
with open(os.path.join(HERE, 'VERIFICATION.txt'), 'w', encoding='utf-8') as fh:
    fh.write('ROUND 3 -- %d checks, %d passed, %d failed\n\n'
             % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
    for n in PASS:
        fh.write('[PASS] %s\n' % n)
    for n in FAIL:
        fh.write('[FAIL] %s\n' % n)
sys.exit(1 if FAIL else 0)
