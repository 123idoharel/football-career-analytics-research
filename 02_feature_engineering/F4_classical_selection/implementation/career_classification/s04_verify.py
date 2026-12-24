# -*- coding: utf-8 -*-
"""
s04 -- verify every figure quoted in PROPOSAL.md against the evidence files.

PROPOSAL.md is written by hand, so each number in it is a transcription that could be wrong. This
script re-derives the quoted figures from the evidence CSVs and fails if any disagrees. It also
re-checks the scope boundary: no estimator, resampling, selection, imputation or scaling call may
appear in any script in this directory.
"""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(HERE, 'evidence')
DOC = os.path.join(HERE, 'PROPOSAL.md')
TXT = open(DOC, encoding='utf-8').read()

PASS, FAIL = [], []


def ck(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print('   [%s] %-66s %s' % ('PASS' if cond else 'FAIL', name, detail))


def quoted(s):
    """Is this literal string present in the document?"""
    return s in TXT


print('=' * 98)
print('s04 -- verifying PROPOSAL.md against evidence/')
print('=' * 98)

F = pd.read_csv(os.path.join(EV, 's02_features.csv'))
for c in ('c_anova', 'c_rho', 'c_cliff', 'scoreable'):
    F[c] = F[c].fillna(False).astype(bool)
S = F[F.scoreable]
OBS = pd.read_csv(os.path.join(EV, 's02_rule_observed.csv'))
NUL = pd.read_csv(os.path.join(EV, 's02_rule_null.csv'))
ST = pd.read_csv(os.path.join(EV, 's02_stage_counts.csv'))
DR = pd.read_csv(os.path.join(EV, 's02_redundancy_drops.csv'))
SL = pd.read_csv(os.path.join(EV, 's02_selected.csv'))
CA = pd.read_csv(os.path.join(EV, 's03_categorical.csv'))
M1 = pd.read_csv(os.path.join(EV, 's01_measures.csv'))

print('\n1. THE RULE TABLE (section 3)')
for rule, o_q, n_q in [('preliminary  F > 0.4', 88.9, 71.3), ('any 1 of 3', 65.4, 26.3),
                       ('at least 2 of 3', 49.6, 6.0), ('all 3 of 3', 42.2, 2.1),
                       ('ANOVA eta2 alone', 49.2, 6.8), ('Spearman alone', 44.9, 2.8),
                       ('Cliff alone', 63.2, 24.8)]:
    o = OBS[OBS.rule == rule]
    n = NUL[NUL.rule == rule]
    po = 100 * o.kept.sum() / o.total.sum()
    pn = 100 * n.kept.sum() / n.total.sum()
    ck('%-22s observed %.1f%% / null %.1f%%' % (rule, o_q, n_q),
       abs(po - o_q) < 0.05 and abs(pn - n_q) < 0.05, 'measured %.1f / %.1f' % (po, pn))

o2 = OBS[OBS.rule == 'at least 2 of 3']
n2 = NUL[NUL.rule == 'at least 2 of 3']
exc = (100 * o2.kept.sum() / o2.total.sum()) - (100 * n2.kept.sum() / n2.total.sum())
best = max(((100 * OBS[OBS.rule == r].kept.sum() / OBS[OBS.rule == r].total.sum())
            - (100 * NUL[NUL.rule == r].kept.sum() / NUL[NUL.rule == r].total.sum()))
           for r in OBS.rule.unique())
ck('2-of-3 has the LARGEST excess of any variant', abs(exc - best) < 1e-9,
   'excess %.1f pp, best over all variants %.1f pp' % (exc, best))
ck('the excess is quoted as 43.7 pp', abs(exc - 43.7) < 0.05 and quoted('43.7 pp'),
   'measured %.1f pp' % exc)

print('\n2. MEASURE-OVERLAP COUNTS (section 3.4)')
for lab, n_q, mask in [
        ('pass ANOVA not Spearman', 107, S.c_anova & ~S.c_rho),
        ('pass Spearman not ANOVA', 35, ~S.c_anova & S.c_rho),
        ('pass Cliff alone', 234, S.c_cliff & ~S.c_anova & ~S.c_rho),
        ('pass all three', 703, S.n_pass == 3),
        ('pass none', 564, S.n_pass == 0)]:
    ck('%-26s = %d' % (lab, n_q), int(mask.sum()) == n_q, 'measured %d' % int(mask.sum()))

print('\n3. THE 3-of-3 COST (section 3.3)')
near = S[(S.eta2 < 0.01) & (S.rho.abs() >= 0.10)
         & (S[['d_Reg_Eli', 'd_Eli_Sup', 'd_Reg_Sup']].abs().max(axis=1) >= 0.147)]
ck('26 feature-cells pass Spearman and Cliff while eta2 falls short', len(near) == 26,
   'measured %d' % len(near))
a5 = S[(S.feature == 'A5_max_fee_log') & (S.version == 'clsA') & (S.pos == 'FWD')
       & (S.setting == 'multi')].iloc[0]
ck('A5_max_fee_log clsA_FWD_multi: eta2 0.0090, rho 0.235, d R->S 0.551',
   abs(a5.eta2 - 0.0090) < 5e-5 and abs(a5.rho - 0.235) < 5e-4
   and abs(a5.d_Reg_Sup - 0.551) < 5e-4,
   'measured %.4f / %.3f / %.3f' % (a5.eta2, a5.rho, a5.d_Reg_Sup))
ck('and it would be REJECTED by a 3-of-3 rule', int(a5.n_pass) == 2,
   'passes %d of 3 criteria' % int(a5.n_pass))

print('\n4. STAGE COUNTS (section 5)')
ck('1,664 numeric candidates', ST.numeric.sum() == 1664, 'measured %d' % ST.numeric.sum())
ck('826 pass relevance', ST.after_relevance.sum() == 826,
   'measured %d' % ST.after_relevance.sum())
ck('704 selected = 42.3%%', ST.after_redundancy.sum() == 704
   and abs(100 * 704 / ST.numeric.sum() - 42.3) < 0.05,
   'measured %d (%.1f%%)' % (ST.after_redundancy.sum(),
                             100 * ST.after_redundancy.sum() / ST.numeric.sum()))
ck('122 redundancy drops', ST.dropped_redundant.sum() == 122 and len(DR) == 122,
   'measured %d (drop records %d)' % (ST.dropped_redundant.sum(), len(DR)))
ck('selected count ranges 20 to 64, not imposed',
   ST.after_redundancy.min() == 20 and ST.after_redundancy.max() == 64,
   'measured %d to %d' % (ST.after_redundancy.min(), ST.after_redundancy.max()))
ck('12 feature-cells parked by the validity gate', ST.unscoreable.sum() == 12,
   'measured %d' % ST.unscoreable.sum())
park = F[~F.scoreable]
ck('of which 4 for coverage and 8 constant at full coverage',
   int((park.coverage < 0.50).sum()) == 4 and int((park.coverage >= 0.50).sum()) == 8,
   '%d / %d' % (int((park.coverage < 0.50).sum()), int((park.coverage >= 0.50).sum())))
# every per-dataset row in the document's table
bad = []
for _, r in ST.iterrows():
    row = '| %s_%s_%s | %d | %d | %d | %d | %d | **%d** |' % (
        r.version, r.pos, r.setting, r.candidates, r.numeric, r.unscoreable,
        r.after_relevance, r.dropped_redundant, r.after_redundancy)
    if row not in TXT:
        bad.append('%s_%s_%s' % (r.version, r.pos, r.setting))
ck('all 16 per-dataset count rows transcribed correctly', not bad,
   'mismatched: %s' % (', '.join(bad) if bad else 'none'))

print('\n5. HISTORICAL RETENTION (section 6.2)')
mu = SL[SL.setting == 'multi']
h = mu[mu.block.str.startswith('historical')]
for b, n_q in [('historical A', 41), ('historical B', 24), ('historical C', 3),
               ('historical D', 2)]:
    got = int((h.block == b).sum())
    ck('%s: %d selected' % (b, n_q), got == n_q, 'measured %d' % got)
ck('3 drops removed historical for current, 3 the other way',
   int(DR.block_dropped.astype(str).str.startswith('historical').sum()) == 3
   and int(DR.block_kept.astype(str).str.startswith('historical').sum()) == 3,
   '%d / %d; the other %d are current-against-current'
   % (int(DR.block_dropped.astype(str).str.startswith('historical').sum()),
      int(DR.block_kept.astype(str).str.startswith('historical').sum()),
      len(DR) - int(DR.block_dropped.astype(str).str.startswith('historical').sum())
      - int(DR.block_kept.astype(str).str.startswith('historical').sum())))
mid = sorted(mu[(mu.version == 'clsB') & (mu.pos == 'MID')
                & (mu.block.str.startswith('historical'))].feature)
ck('clsB_MID_multi retains 9 named historical features',
   len(mid) == 9 and all(('`%s`' % f) in TXT for f in mid), ', '.join(mid))
for _, r in SL[SL.setting == 'multi'].groupby(['version', 'pos']).size().items():
    pass
bad = []
for (v, p), gg in mu.groupby(['version', 'pos']):
    nh = int(gg.block.str.startswith('historical').sum())
    row = '| %s_%s_multi | %d | %d | **%d** |' % (v, p, len(gg), len(gg) - nh, nh)
    if row not in TXT:
        bad.append('%s_%s' % (v, p))
ck('all 8 historical-retention rows transcribed correctly', not bad,
   'mismatched: %s' % (', '.join(bad) if bad else 'none'))

print('\n6. CATEGORICAL FIGURES (section 4)')
ft, pp = CA[CA.variable == 'foot'], CA[CA.variable == 'pos_primary']
ck('foot: 2-3 indicators, max pairwise |r| 1.000, min prevalence 0.0017',
   ft.onehot_width.min() == 2 and ft.onehot_width.max() == 3
   and abs(ft.max_pairwise_r.max() - 1.0) < 1e-6
   and abs(ft.min_prevalence.min() - 0.0017) < 5e-5,
   'measured %d-%d / %.3f / %.5f' % (ft.onehot_width.min(), ft.onehot_width.max(),
                                     ft.max_pairwise_r.max(), ft.min_prevalence.min()))
ck('pos_primary: 5-26 indicators, max |r| 0.504, min prevalence 0.00050',
   pp.onehot_width.min() == 5 and pp.onehot_width.max() == 26
   and abs(pp.max_pairwise_r.max() - 0.504) < 5e-4
   and abs(pp.min_prevalence.min() - 0.00050) < 5e-6,
   'measured %d-%d / %.3f / %.5f' % (pp.onehot_width.min(), pp.onehot_width.max(),
                                     pp.max_pairwise_r.max(), pp.min_prevalence.min()))
ck('pos_primary indicators are ALL below the 0.90 redundancy threshold',
   bool((pp.max_pairwise_r < 0.90).all()), 'max observed %.3f' % pp.max_pairwise_r.max())
ck('foot indicators are ABOVE it, so the stage prunes the dependent level itself',
   bool((ft.max_pairwise_r >= 0.90).all()), 'min observed %.3f' % ft.max_pairwise_r.min())
for p, lo, hi, nsel in [('GK', 0.0040, 0.0314, 1), ('DEF', 0.0001, 0.0002, 0),
                        ('MID', 0.0008, 0.0057, 0), ('FWD', 0.0073, 0.0312, 3)]:
    g = ft[ft.pos == p]
    ck('foot %-4s eta2 %.4f-%.4f, %d of 4 cells select' % (p, lo, hi, nsel),
       abs(g.eta2.min() - lo) < 5e-5 and abs(g.eta2.max() - hi) < 5e-5
       and int(g.passes.sum()) == nsel,
       'measured %.4f-%.4f, %d select' % (g.eta2.min(), g.eta2.max(), int(g.passes.sum())))
ck('pos_primary selects in 9 of 12 cells, eta2 0.0066-0.0280',
   int(pp.passes.sum()) == 9 and len(pp) == 12
   and abs(pp.eta2.min() - 0.0066) < 5e-5 and abs(pp.eta2.max() - 0.0280) < 5e-5,
   'measured %d of %d, %.4f-%.4f' % (int(pp.passes.sum()), len(pp),
                                     pp.eta2.min(), pp.eta2.max()))

print('\n7. COVERAGE AND CLASS FIGURES (section 7)')
ck('270 of 1,664 feature-cells below full coverage',
   int((M1.coverage < 1.0).sum()) == 270 and len(M1) == 1664,
   'measured %d of %d' % (int((M1.coverage < 1.0).sum()), len(M1)))
ck('lowest coverage 0.261', abs(M1.coverage.min() - 0.261) < 5e-4,
   'measured %.4f (%s)' % (M1.coverage.min(), M1.loc[M1.coverage.idxmin(), 'feature']))
ck('median |rho| 0.086 at coverage 0.95-1.00 and 0.163 at 0.80-0.95',
   abs(M1[(M1.coverage >= 0.95)].rho.abs().median() - 0.086) < 5e-4
   and abs(M1[(M1.coverage >= 0.80) & (M1.coverage < 0.95)].rho.abs().median() - 0.163) < 5e-4,
   'measured %.3f / %.3f' % (M1[(M1.coverage >= 0.95)].rho.abs().median(),
                             M1[(M1.coverage >= 0.80) & (M1.coverage < 0.95)].rho.abs().median()))

print('\n8. SCOPE BOUNDARY')
_T = ['cross' + '_val', 'K' + 'Fold', 'Strat' + 'ified', 'Random' + 'Forest',
      'Logistic' + 'Reg', 'Gradient' + 'Boost', 'XG' + 'B', 'LGB' + 'M',
      'train' + '_test_split', 'Select' + 'K', 'feature' + '_importance',
      'permutation' + '_imp', r'\.fit' + r'\(', 'Simple' + 'Imputer',
      'Standard' + 'Scaler', 'fillna' + r'\(0\)', 'read' + '_parquet.*test']
pat = re.compile('|'.join(_T))
hits = []
SD = os.path.join(HERE, 'scripts')
for fn in sorted(os.listdir(SD)):
    if fn.endswith('.py'):
        for i, ln in enumerate(open(os.path.join(SD, fn), encoding='utf-8'), 1):
            if pat.search(ln):
                hits.append('%s:%d' % (fn, i))
ck('no estimator, resampling, selection, imputation or scaling call in any script', not hits,
   'hits: %s' % (', '.join(hits) if hits else 'none'))
srcs = [open(os.path.join(SD, f), encoding='utf-8').read()
        for f in os.listdir(SD) if f.endswith('.py')]
ck('every dataset read is filtered to the development split',
   all(("eq('development')" in s) for s in srcs if 'read_parquet' in s),
   'each loader filters split == development')
ck('both random procedures are seeded',
   all('default_rng(' in s for s in srcs if 'random' in s), 'default_rng(20261220/20261222)')

print('\n' + '=' * 98)
print('%d checks, %d passed, %d FAILED' % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
print('=' * 98)
with open(os.path.join(HERE, 'VERIFICATION.txt'), 'w', encoding='utf-8') as fh:
    fh.write('%d checks, %d passed, %d failed\n\n' % (len(PASS) + len(FAIL), len(PASS), len(FAIL)))
    for n in PASS:
        fh.write('[PASS] %s\n' % n)
    for n in FAIL:
        fh.write('[FAIL] %s\n' % n)
sys.exit(1 if FAIL else 0)
