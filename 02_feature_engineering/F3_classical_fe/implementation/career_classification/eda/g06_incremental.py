# -*- coding: utf-8 -*-
"""
G06 -- MARGINAL, CONDITIONAL, COMPLEMENTARY, INCREMENTAL: THE FOUR LEVELS, MEASURED SEPARATELY.

The brief asks these four to be distinguished carefully. They are four different questions and this
script answers each with its own statistic:

  MARGINAL       Does the block separate the classes AT ALL, on its own?
                 -> out-of-fold AUC of the block alone.
  CONDITIONAL    Does it still separate them once the other blocks are present?
                 -> out-of-fold AUC gain when the block is added LAST to everything else.
  COMPLEMENTARY  Is its information DISTINCT from the others, or a restatement of them?
                 -> the gap between marginal strength and conditional gain. A block that is strong
                    alone and adds nothing last is redundant; one that is weak alone and adds when
                    last carries complementary information (a suppressor-type relationship).
  INCREMENTAL    Is the conditional gain bigger than the gain a block of NOISE would produce?
                 -> the same comparison with the block's values permuted across rows.

  6.5 then states the CONTROLLED EXPERIMENT that would settle what this design cannot.

WHY ALL FOUR ARE NEEDED
  g05 produced one case of each failure mode: market-value growth looked incremental and was a
  re-parameterisation; role purity looked marginal and added nothing; professional performance has
  a large marginal effect and a near-zero conditional one. A single statistic would have called at
  least one of those wrong.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, BLOCKS, Out, load, metrics, cv_block_score, nested_gain,
                   perm_nested_gain, binary_target, fmt)

NPERF = 5
O = Out('g06_incremental.txt')
O.head('G06 -- THE FOUR LEVELS OF EVIDENCE, MEASURED SEPARATELY')
O('   Development rows only. Diagnostic models are instruments, not model development -- see the')
O('   header of _deep.py. Target throughout: Superstar against Elite and Regular combined.')

SCAN = pd.read_csv(os.path.join(EV, 'g03_contrast_scan.csv'), encoding='utf-8-sig')


def perf_block(ver, pos, k=NPERF):
    g = SCAN[(SCAN.version == ver) & (SCAN.pos == pos) & (SCAN.contrast == 'Reg|Sup')]
    g = g.reindex(g.delta.abs().sort_values(ascending=False).index)
    return list(g.metric.head(k))


def blocks_for(ver, pos):
    b = dict(BLOCKS)
    b['PERFORMANCE'] = perf_block(ver, pos)
    return b


# ---------------------------------------------------------------- the four measurements
ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dd, y = binary_target(d, 'Superstar')
        B = blocks_for(ver, pos)
        allc = [c for v in B.values() for c in v]
        for name, cols in B.items():
            alone = cv_block_score(dd, cols, y, n_repeats=10)
            others = [c for c in allc if c not in cols]
            last = nested_gain(dd, others, cols, y, n_repeats=10)
            if alone is None or last is None:
                continue
            pm, p95 = perm_nested_gain(dd, others, cols, y, n_perm=8, n_repeats=4)
            ROWS.append(dict(
                version=ver, pos=pos, block=name, k=len(cols),
                n=alone['n'], n_pos=alone['n_pos'],
                marginal_auc=float(np.nanmean(alone['auc'])),
                marginal_dev=float(alone['deviance'].mean()),
                cond_d_auc=last['d_auc'], cond_d_auc_lo=last['d_auc_lo'],
                cond_d_auc_hi=last['d_auc_hi'], cond_d_dev=last['d_dev'],
                repeats_pos=last['frac_repeats_positive'],
                perm_d_dev=pm, perm_p95=p95,
                beats_null=bool(last['d_dev'] > p95)))
R = pd.DataFrame(ROWS)
R['complementarity'] = R.cond_d_auc - (R.marginal_auc - 0.5)
R.to_csv(os.path.join(EV, 'g06_four_levels.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 6.1 the table
O.head('6.1 THE FOUR LEVELS, BY BLOCK AND CELL')
O('   marginal AUC  : the block alone, out of fold (0.500 = no separation)')
O('   added-last    : AUC gain when the block is added to ALL the other blocks')
O('   permuted      : the deviance gain the same addition produces with the block\'s values shuffled')
O('   verdict       : INCREMENTAL only if the real deviance gain exceeds the permuted 95th centile')
O()
for ver in VER:
    for pos in POS:
        g = R[(R.version == ver) & (R.pos == pos)]
        if not len(g):
            continue
        O('   %s / %-4s   n = %s, Superstars = %d'
          % (ver.replace('classification_', 'V'), pos,
             format(int(g.n.iloc[0]), ',d'), int(g.n_pos.iloc[0])))
        O('      %-13s %3s %12s %22s %11s   %s'
          % ('block', 'k', 'marginal AUC', 'added-last d_AUC [rep]', 'permuted', 'verdict'))
        for r in g.sort_values('marginal_auc', ascending=False).itertuples():
            O('      %-13s %3d %12s %8s [%6s,%6s] %11s   %s'
              % (r.block, r.k, fmt(r.marginal_auc, 4), fmt(r.cond_d_auc, 4),
                 fmt(r.cond_d_auc_lo, 3), fmt(r.cond_d_auc_hi, 3), fmt(r.perm_d_dev, 4),
                 'INCREMENTAL' if r.beats_null else '-'))
        O()

# ---------------------------------------------------------------- 6.2 pooled
O.head('6.2 POOLED OVER THE EIGHT CELLS -- WHICH BLOCKS CARRY WHAT')
O('   %-13s %14s %16s %14s %13s   %s'
  % ('block', 'mean marg AUC', 'mean added-last', 'cells it helps', 'INCREMENTAL', 'reading'))
O('-' * 104)
SUM = []
for name in list(BLOCKS) + ['PERFORMANCE']:
    g = R[R.block == name]
    if not len(g):
        continue
    ma = float(g.marginal_auc.mean())
    cd = float(g.cond_d_auc.mean())
    helps = int((g.cond_d_dev > 0).sum())
    inc = int(g.beats_null.sum())
    if ma > 0.60 and cd <= 0.005:
        read = 'strong alone, REDUNDANT last'
    elif ma <= 0.58 and cd > 0.005:
        read = 'weak alone, COMPLEMENTARY'
    elif ma > 0.60 and cd > 0.005:
        read = 'strong and complementary'
    else:
        read = 'weak throughout'
    O('   %-13s %14s %16s %8d of %-3d %8d of %-3d   %s'
      % (name, fmt(ma, 4), fmt(cd, 4), helps, len(g), inc, len(g), read))
    SUM.append(dict(block=name, mean_marginal_auc=ma, mean_cond_d_auc=cd,
                    cells_helped=helps, cells_incremental=inc, n_cells=len(g), reading=read))
S = pd.DataFrame(SUM)
S.to_csv(os.path.join(EV, 'g06_block_summary.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 6.3 the headline contrast
O.head('6.3 THE REDUNDANCY-VERSUS-COMPLEMENTARITY PICTURE')
O('   The two quantities disagree, and that disagreement is the point:')
O()
strong_alone = S[S.mean_marginal_auc > 0.60].sort_values('mean_marginal_auc', ascending=False)
O('   Blocks that separate the classes WELL ON THEIR OWN:')
for r in strong_alone.itertuples():
    O('     %-13s marginal AUC %.4f   adds %+.4f when entered last'
      % (r.block, r.mean_marginal_auc, r.mean_cond_d_auc))
O()
comp = S[S.mean_cond_d_auc > 0.005].sort_values('mean_cond_d_auc', ascending=False)
O('   Blocks that ADD when entered last (the complementary ones):')
if len(comp):
    for r in comp.itertuples():
        O('     %-13s adds %+.4f last, from a marginal AUC of only %.4f'
          % (r.block, r.mean_cond_d_auc, r.mean_marginal_auc))
else:
    O('     NONE -- no block adds more than +0.005 AUC on average when entered last.')
O()
O('   WHAT THIS MEANS. The information in these eight datasets is heavily SHARED. Several blocks')
O('   each separate the classes on their own, and then add almost nothing once the others are')
O('   present, because they are all measuring the same latent thing -- how good the player is and')
O('   how good his surroundings are. For feature engineering this is the single most consequential')
O('   result in the investigation:')
O('     * expanding the feature count is not the way to improve this problem;')
O('     * the gain must come from representing the SHARED signal more efficiently -- fewer, better')
O('       conditioned quantities -- not from adding more views of it;')
O('     * and a feature must be judged by what it adds LAST, never by its own separation.')

# ---------------------------------------------------------------- 6.4 version and position
O.head('6.4 DOES THE PICTURE DEPEND ON POSITION OR VERSION?')
O('   %-13s %18s %18s %18s %18s'
  % ('block', 'GK added-last', 'DEF added-last', 'MID added-last', 'FWD added-last'))
O('-' * 104)
pv = R.pivot_table(index='block', columns='pos', values='cond_d_auc', aggfunc='mean')
pv = pv.reindex(columns=[p for p in POS if p in pv.columns])
for b in pv.index:
    O('   %-13s %18s %18s %18s %18s'
      % (b, fmt(pv.loc[b].get('GK'), 4), fmt(pv.loc[b].get('DEF'), 4),
         fmt(pv.loc[b].get('MID'), 4), fmt(pv.loc[b].get('FWD'), 4)))
pv.to_csv(os.path.join(EV, 'g06_by_position.csv'), encoding='utf-8-sig')
O()
vv = R.pivot_table(index='block', columns='version', values='cond_d_auc', aggfunc='mean')
O('   By version (consistency under the label rule, NOT replication -- see g01.3):')
for b in vv.index:
    O('     %-13s A %8s   B %8s   difference %8s'
      % (b, fmt(vv.loc[b].get('classification_A'), 4), fmt(vv.loc[b].get('classification_B'), 4),
         fmt(vv.loc[b].get('classification_B', np.nan)
             - vv.loc[b].get('classification_A', np.nan), 4)))
vv.to_csv(os.path.join(EV, 'g06_by_version.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 6.5 the experiment
O.head('6.5 THE CONTROLLED EXPERIMENT THIS DESIGN CANNOT REPLACE -- SUBMITTED FOR APPROVAL')
O('   Everything above is diagnostic. It uses a FIXED linear instrument on the development split,')
O('   which is deliberately conservative but means a genuine gain could be missed in three ways:')
O('     (a) the relationship is not linear in the inputs the instrument was given;')
O('     (b) a proposed feature is informative only in combination with another proposed feature;')
O('     (c) the regularisation strength, fixed at C = 1.0, is wrong for this many columns.')
O()
O('   PROPOSED EXPERIMENT -- "does the engineered feature set beat the raw candidate set?"')
O('     DESIGN           paired comparison on identical folds: RAW candidate inputs against RAW +')
O('                      the approved engineered features, nothing else different.')
O('     POPULATION       the development split only. The test split stays sealed until the single')
O('                      final evaluation.')
O('     PROTOCOL         repeated stratified k-fold (5 x 10) nested inside the development split,')
O('                      with the regularisation chosen INSIDE each training fold, so the')
O('                      comparison is not contaminated by tuning.')
O('     OUTCOME MEASURE  out-of-fold deviance and AUC for Superstar-vs-rest, plus the ordinal')
O('                      three-class log-loss, reported per position and per version.')
O('     DECISION RULE    a feature family is retained only if the paired gain is positive in the')
O('                      MAJORITY OF POSITIONS, since position is the only genuine replication')
O('                      axis available (g01.3). Version agreement does not count as replication.')
O('     CONTROL          the same comparison with the engineered features permuted, to quantify')
O('                      the gain attributable to extra columns alone.')
O('     WHAT IT CANNOT   it still cannot prove generalisation beyond this sample. It bounds the')
O('     SETTLE           in-sample optimism; the sealed test split remains the only clean estimate.')
O()
O('   THIS EXPERIMENT IS NOT RUN HERE. Running it means fitting models to compare feature sets,')
O('   which is the stage the brief withholds. It is specified so it can be approved or amended')
O('   before anyone runs it.')

O.head('WHAT G06 ESTABLISHES')
O('   1. Marginal strength and conditional contribution DISAGREE systematically in these data.')
O('      %s' % '; '.join('%s: alone %.3f, last %+.4f' % (r.block, r.mean_marginal_auc,
                                                         r.mean_cond_d_auc)
                         for r in S.sort_values('mean_marginal_auc', ascending=False)
                         .head(3).itertuples()))
O('   2. %d of %d block-cells show an INCREMENTAL contribution above the permuted null.'
  % (int(R.beats_null.sum()), len(R)))
O('   3. The information is heavily shared, so the construction goal is EFFICIENCY OF')
O('      REPRESENTATION, not coverage. This is the finding that governs the decision table.')
O('   4. The controlled experiment that would settle what remains is specified in 6.5 and awaits')
O('      approval. It is not run.')
O.save()
