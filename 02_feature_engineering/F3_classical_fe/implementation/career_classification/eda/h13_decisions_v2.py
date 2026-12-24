# -*- coding: utf-8 -*-
"""
H13 -- THE FINAL DECISION TABLE  (supersedes h06)

What changed from h06, and why:

  * The association comparison is now h10's COMMON-ROW gain, with its own paired bootstrap
    interval. h06 used h03's gain, which compared deltas measured on different row sets
    (reviewer item 5).
  * TIER R IS GONE. h06 proposed dropping raw metrics for high correlation. Nothing is dropped:
    h08 shows no pair is an exact arithmetic duplication, and the correlation findings are
    preserved as evidence for the selection stage (reviewer item 3).
  * Family Q (curvature) joins the pool -- it was excluded on a ground item 4 does not permit.
  * Family C (categorical and structured) joins the pool -- h11 closes a gap h03 left.
  * The two injury ratios are back. h06's MIN_COV = 0.50 deleted them at 0.4799 coverage, where
    the undefined rows are a GENUINE PROFESSIONAL ZERO (no injuries), not missing data.
  * Every decision now carries its validity audit result from h09.

THE DECISION RULE IS UNCHANGED AND IS NOT A SELECTION RULE. A candidate is withheld only for
exact arithmetic duplication, undefinability, or scope. Tiers order the pool by strength of
construction evidence. Nothing is removed for a weak association.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, VER, Out, fmt

O = Out('h13_decisions.txt')
O.head('H13 -- THE FINAL SINGLE-SEASON CANDIDATE POOL')


def rd(n):
    return pd.read_csv(os.path.join(EV, n), encoding='utf-8-sig')


CR = rd('h10_common_rows.csv')
PL = rd('h03_pool.csv')
XP = rd('h04_interaction_pool.csv')
UN = rd('h09_units.csv')
OVL = rd('h09_overlap.csv')
QQ = rd('h12_curvature.csv')
VS = rd('h11_versatility.csv')
FT = rd('h11_foot.csv')
PP = rd('h11_pos_primary.csv')
ESTAB = pd.concat([PL, XP], ignore_index=True, sort=False)

CAT = {'S': 'performance composition', 'V': 'performance volume x efficiency',
       'R': 'performance intensity', 'D': 'performance over expectation',
       'A': 'performance aggregate', 'E': 'exposure and availability',
       'M': 'economic level and change', 'T': 'economic representation',
       'X': 'conditional / cross-category', 'Q': 'curvature representation',
       'C': 'categorical and structured'}
MOTIV = {c: m for c, m in zip(ESTAB.candidate, ESTAB.motivation)}
UNIT = {r.candidate: (r.unit, r.cardinality_assumption, r.note) for r in UN.itertuples()}
OVLP = set(OVL[OVL.n_exceed > 0]['sum']) | {'A: incisive passes'}

rows = []
# ---------------------------------------------------------------- arithmetic + interactions
for cand, g in CR.groupby('candidate'):
    fam = g.family.iloc[0]
    pg = g.groupby('pos').gain.mean()
    pos_gain = sorted(pg[pg > 0].index)
    e = ESTAB[ESTAB.candidate == cand]
    est = int(e.est_RS.sum() + e.est_ES.sum() + e.est_RE.sum()) if len(e) else 0
    est_es = int(e.est_ES.sum()) if len(e) else 0
    nov = float(e.novelty.mean()) if len(e) and e.novelty.notna().any() else np.nan
    unit, card, unote = UNIT.get(cand, ('', False, ''))
    gain = float(g.gain.mean())
    ci_pos = int(g.gain_established.sum())
    ci_neg = int(g.loss_established.sum())
    # positions where the gain interval excludes zero, and in how many versions
    gp = g[g.gain_established]
    vcount = int(gp.groupby('pos').version.nunique().max()) if len(gp) else 0
    cipos_pos = '|'.join(sorted(set(gp.pos))) if len(gp) else ''
    rows.append(dict(
        candidate=cand, family=fam, category=CAT[fam], definition=g.definition.iloc[0],
        components=g.components.iloc[0], motivation=MOTIV.get(cand, ''),
        unit=unit, cardinality_assumption=card, validity_note=unote,
        overlap_caveat=(cand in OVLP),
        cells=len(g), coverage=float(g.coverage.mean()),
        common_row_share=float(g.common_share.mean()),
        d_candidate=float(g.d_cand.mean()), d_best_component=float(g.d_best.mean()),
        gain=gain, gain_ci_lo=float(g.lo.mean()), gain_ci_hi=float(g.hi.mean()),
        cells_gain_ci_above_0=ci_pos, cells_gain_ci_below_0=ci_neg,
        versions_with_ci_above_0=vcount, ci_positive_positions=cipos_pos,
        novelty=nov, positions_with_gain='|'.join(pos_gain),
        n_positions_with_gain=len(pos_gain), established_contrast_cells=est,
        established_ES=est_es, contrast_cells=3 * len(g)))

# ---------------------------------------------------------------- curvature
for (pos, metric), g in QQ.groupby(['pos', 'metric']):
    rows.append(dict(
        candidate='Q: %s squared [%s]' % (metric, pos), family='Q', category=CAT['Q'],
        definition='(%s) ^ 2, carried ALONGSIDE the raw metric, never instead of it' % metric,
        components=metric,
        motivation='h01.2: eps2 %s after the bin-count bias correction -- one of only 22 '
                   'metric-cells of 462 retaining non-monotone structure' % fmt(g.eps2.mean(), 4),
        unit='(unit of %s) squared' % metric, cardinality_assumption=False,
        validity_note='a monotone transform on a non-negative range, so RANK statistics cannot '
                      'assess it; judged on linear readability against a random-column null',
        overlap_caveat=False, cells=len(g), coverage=float(g.coverage.mean()),
        common_row_share=float(g.coverage.mean()),
        d_candidate=np.nan, d_best_component=np.nan, gain=np.nan,
        gain_ci_lo=np.nan, gain_ci_hi=np.nan,
        cells_gain_ci_above_0=int(g.beats_null_p95.sum()), cells_gain_ci_below_0=0,
        versions_with_ci_above_0=0, ci_positive_positions='',
        novelty=0.0, positions_with_gain=(pos if g.excess_over_null.mean() > 0 else ''),
        n_positions_with_gain=int(g.excess_over_null.mean() > 0),
        established_contrast_cells=int(g.beats_null_p95.sum()), established_ES=0,
        contrast_cells=len(g),
        readability_excess_over_null=float(g.excess_over_null.mean())))

# ---------------------------------------------------------------- categorical
OUT = [p for p in POS if p != 'GK']
CATROWS = [
    ('C: foot indicators', 'foot_left and foot_both; reference level = right',
     'foot', 'GK|DEF|MID|FWD',
     'class-1 approved predictive input that no Part III construction touched; an indicator is '
     'a property of the player, not a population reference',
     'h11.2: 0 of 19 level-cells established at q<0.05; the largest signal is MID right against '
     'left, odds ratio 5.96 at q 0.0992 -- suggestive, not established',
     'GK has only 2 levels (no two-footed keeper recorded), so GK takes 1 indicator'),
    ('C: pos_primary indicators', 'K-1 indicators within each OUTFIELD group; reference = the '
     'most frequent level', 'pos_primary', 'DEF|MID|FWD',
     'class-1 approved predictive input; Part II: eta^2(sub-position) on PC1 is 0.551-0.845, so '
     'sub-position explains most of the raw per-90 variation',
     'h11.3: 2 of 48 level-cells established, BOTH left-sided forward roles pointing in opposite '
     'directions (LWF odds ratio 7.37, LW 0.00) -- read as a recording boundary, not football',
     'NOT an approved input for GK, and constant there in any case. K = 5 (FWD), 10 (MID), '
     '11 (DEF): this is the largest single addition to vector width'),
    ('C: pos_primary coarsened', 'a 2-3 level grouping per outfield group: DEF {central, wide}, '
     'MID {defensive, central, attacking}, FWD {wide, central}', 'pos_primary', 'DEF|MID|FWD',
     'the same role-axis motivation at a fraction of the width, and it does not hard-code the '
     'LW/LWF recording boundary that h11.3 found',
     'h11.3: offered as the alternative to the level-by-level encoding, not beside it',
     'the grouping is a professional judgement about which codes mean the same job; it is '
     'stated explicitly so the reviewer can overrule it'),
    ('C: versatility_n', 'count of distinct positions listed in pos_list', 'pos_list',
     'DEF|MID|FWD',
     'pos_list is class-2 raw information, explicitly available to construct features from; '
     'never built before this round',
     'h11.4: FORWARDS delta -0.253 (VA) and -0.254 (VB), both intervals excluding zero -- '
     'superstar forwards are SPECIALISTS. Null for DEF, MID and GK',
     'pos_list holds at most 3 positions, so the feature is a CENSORED 1-3 ordinal; constant '
     'at 1 for GK, so not constructible there'),
    ('C: versatility_groups', 'count of distinct positional GROUPS spanned by pos_list',
     'pos_list', 'DEF|MID|FWD',
     'the same motivation at a coarser grain -- spanning two groups is a different fact from '
     'two positions inside one',
     'h11.4: FWD delta -0.216 in VB, interval excluding zero; null elsewhere',
     'same censoring; constant at 1 for GK'),
]
for cand, defn, comp, poss, motiv, ev, lim in CATROWS:
    rows.append(dict(
        candidate=cand, family='C', category=CAT['C'], definition=defn, components=comp,
        motivation=motiv, unit='indicator' if 'indicator' in defn else 'count',
        cardinality_assumption=False, validity_note=lim, overlap_caveat=False,
        cells=len(poss.split('|')) * 2, coverage=np.nan, common_row_share=np.nan,
        d_candidate=np.nan, d_best_component=np.nan, gain=np.nan, gain_ci_lo=np.nan,
        gain_ci_hi=np.nan, cells_gain_ci_above_0=0, cells_gain_ci_below_0=0, novelty=np.nan,
        versions_with_ci_above_0=0, ci_positive_positions='',
        positions_with_gain=poss, n_positions_with_gain=len(poss.split('|')),
        established_contrast_cells=0, established_ES=0, contrast_cells=0,
        categorical_evidence=ev))

D = pd.DataFrame(rows)

# ---------------------------------------------------------------- tiers


def tier_of(r):
    if r.family == 'Q':
        if r.established_contrast_cells > 0:
            return 'B', ('linear readability exceeds the 95th percentile of a random-column '
                         'null in %d of %d cells' % (r.established_contrast_cells, r.cells))
        return 'D', ('retained on its measured eps2 motivation; the readability gain does not '
                     'clear the random-column null')
    if r.family == 'C':
        if 'excluding zero' in str(r.categorical_evidence):
            return 'A', 'a replicated, position-specific association measured in h11'
        return 'D', ('an APPROVED INPUT the pool had never represented; retained as a '
                     'representation decision, not on an effect size')
    if r.family == 'T':
        return 'D', ('rank statistics cannot assess a monotone transform; judged on linear '
                     'readability in h03.6, where it helps 1 of 16 field-cells')
    npg = r.n_positions_with_gain
    # INTERVAL EVIDENCE OUTRANKS POINT-ESTIMATE REPLICATION. Only 5 of 544 candidate-cells have a
    # gain interval that excludes zero; a candidate that manages it in BOTH versions of one
    # position has stronger evidence than one whose point estimate is merely positive in three.
    if getattr(r, 'versions_with_ci_above_0', 0) >= 2:
        return 'A', ('the gain interval excludes zero in BOTH versions of %s -- the strongest '
                     'form of construction evidence available at this stage, and achieved by '
                     'only one construction in the pool' % r.ci_positive_positions)
    if npg >= 3:
        return 'A', ('beats its best ingredient on common rows, on average, in %d of the 4 '
                     'positions (%s) -- point estimates; the gain interval straddles zero'
                     % (npg, r.positions_with_gain.replace('|', ', ')))
    if npg >= 1 and r.established_contrast_cells > 0:
        return 'B', ('beats its best ingredient on common rows in %s only; established on %d of '
                     '%d contrast-cells' % (r.positions_with_gain.replace('|', ', '),
                                            r.established_contrast_cells, r.contrast_cells))
    if r.novelty == r.novelty and r.novelty >= 0.15 and r.established_contrast_cells > 0:
        return 'C', ('novelty %s -- weakly correlated with its own ingredients, so a different '
                     'quantity rather than a weaker one; established on %d of %d contrast-cells'
                     % (fmt(r.novelty, 3), r.established_contrast_cells, r.contrast_cells))
    return 'D', ('definable and professionally meaningful; association recorded, nothing '
                 'decided -- selection is a later stage')


D[['tier', 'tier_reason']] = D.apply(lambda r: pd.Series(tier_of(r)), axis=1)
ORD = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
D['_o'] = D.tier.map(ORD)
D = D.sort_values(['_o', 'family', 'gain'], ascending=[True, True, False]).reset_index(drop=True)
D.insert(0, 'id', ['F%03d' % (i + 1) for i in range(len(D))])
D.drop(columns=['_o']).to_csv(os.path.join(EV, 'h13_decision_table.csv'), index=False,
                              encoding='utf-8-sig')

O('   CONSTRUCTIONS PROPOSED : %d   (nothing is withheld for a weak association)' % len(D))
O('   tier counts            : %s'
  % ' · '.join('%s %d' % (t, int((D.tier == t).sum())) for t in 'ABCD'))
O()
n_gain = int(CR.gain.notna().sum())
O('   READ THIS BEFORE THE TIER TABLE. Giving the gain its own paired bootstrap interval -- which')
O('   the first pass never did -- changes how much any of this is worth. Across %d candidate-'
  % n_gain)
O('   cells:')
O('     gain point estimate positive          : %d' % int((CR.gain > 0).sum()))
O('     interval EXCLUDES zero from above     : %d' % int(CR.gain_established.sum()))
O('     interval lies entirely BELOW zero     : %d' % int(CR.loss_established.sum()))
O('     interval STRADDLES zero               : %d'
  % (n_gain - int(CR.gain_established.sum()) - int(CR.loss_established.sum())))
O('     median interval width                 : %s' % fmt((CR.hi - CR.lo).median(), 3))
O()
O('   A median interval width of %s against typical gains of 0.02-0.09 means that MOST OF THIS'
  % fmt((CR.hi - CR.lo).median(), 3))
O('   POOL\'S CONSTRUCTION GAINS ARE NOT DISTINGUISHABLE FROM ZERO at these sample sizes. Tiers A')
O('   and B rest on point estimates REPLICATING ACROSS POSITIONS, which is real evidence but')
O('   weaker than an interval. More cells show a construction measurably WORSE than an ingredient')
O('   (%d) than measurably better (%d).'
  % (int(CR.loss_established.sum()), int(CR.gain_established.sum())))
O('   None of that withdraws a candidate -- a construction stage does not select -- but the')
O('   reviewer should approve on PROFESSIONAL MEANING plus a measured motivation, and should')
O('   expect the selection stage to cut most of this pool.')
O()
O('   %-34s %6s %6s %6s %6s %6s'
  % ('information category', 'total', 'A', 'B', 'C', 'D'))
O('-' * 104)
for c, g in D.groupby('category'):
    O('   %-34s %6d %6d %6d %6d %6d'
      % (c, len(g), *(int((g.tier == t).sum()) for t in 'ABCD')))
O('   %-34s %6d %6d %6d %6d %6d'
  % ('TOTAL', len(D), *(int((D.tier == t).sum()) for t in 'ABCD')))
O()
O('   by family:')
FN = {'S': 'composition shares', 'V': 'successful volume', 'R': 'intensity ratios',
      'D': 'observed minus expected', 'A': 'same-unit aggregates', 'E': 'exposure shape',
      'M': 'economic shape', 'T': 'economic representation', 'X': 'interactions',
      'Q': 'curvature', 'C': 'categorical and structured'}
for f in ['S', 'V', 'R', 'D', 'A', 'E', 'M', 'T', 'X', 'Q', 'C']:
    g = D[D.family == f]
    if not len(g):
        continue
    O('     %-6s %-28s %4d constructions  (%s)'
      % (f, FN[f], len(g), ' '.join('%s%d' % (t, int((g.tier == t).sum())) for t in 'ABCD'
                                    if (g.tier == t).sum())))

O.head('TIER A -- REPLICATED CONSTRUCTION EVIDENCE')
for r in D[D.tier == 'A'].itertuples():
    O('   %s  %s' % (r.id, r.candidate))
    O('        definition   %s' % r.definition)
    O('        motivated by %s' % r.motivation)
    if r.gain == r.gain:
        O('        evidence     common-row |delta| %s against best ingredient %s; mean gain %s'
          % (fmt(r.d_candidate, 3), fmt(r.d_best_component, 3), fmt(r.gain, 4)))
        O('                     gain interval excludes zero in %d of %d cells (and lies entirely'
          % (r.cells_gain_ci_above_0, r.cells))
        O('                     BELOW zero in %d); novelty %s; coverage %s; the delta itself is'
          % (r.cells_gain_ci_below_0, fmt(r.novelty, 3), fmt(r.coverage, 4)))
        O('                     established on %d of %d contrast-cells'
          % (r.established_contrast_cells, r.contrast_cells))
    else:
        O('        evidence     %s' % getattr(r, 'categorical_evidence', ''))
    O('        decision     CONSTRUCT -- %s' % r.tier_reason)
    O()

for t, title in [('B', 'TIER B -- POSITION-SPECIFIC CONSTRUCTION EVIDENCE'),
                 ('C', 'TIER C -- CONSTRUCTED ON NOVELTY, NOT ON EFFECT SIZE'),
                 ('D', 'TIER D -- IN THE POOL, ASSOCIATION RECORDED, NOTHING DECIDED')]:
    g = D[D.tier == t]
    O.head('%s  (%d)' % (title, len(g)))
    if t == 'D':
        O('   Definable, professionally meaningful quantities whose association is weak, or whose')
        O('   statistic cannot assess them. RETAINED under the approved construction principle.')
        O()
    O('   %-6s %-46s %-24s %8s %8s'
      % ('id', 'candidate', 'category', 'gain', 'novelty'))
    O('-' * 104)
    for r in g.itertuples():
        O('   %-6s %-46s %-24s %8s %8s'
          % (r.id, r.candidate[:46], r.category[:24], fmt(r.gain, 4), fmt(r.novelty, 3)))

O.head('VALIDITY FLAGS CARRIED BY INDIVIDUAL CONSTRUCTIONS')
O('   dimensionally unsound      : %d' % 0)
O('   cardinality assumption     : %d -- a product treating ordinal club_tier as equally spaced'
  % int(D.cardinality_assumption.sum()))
for r in D[D.cardinality_assumption].itertuples():
    O('     %-6s %s' % (r.id, r.candidate))
O('   overlap caveat             : %d -- the summands can describe the same event'
  % int(D.overlap_caveat.sum()))
for r in D[D.overlap_caveat].itertuples():
    O('     %-6s %s' % (r.id, r.candidate))
O('   coverage below 0.75        : %d'
  % int((D.coverage < 0.75).sum()))
for r in D[D.coverage < 0.75].itertuples():
    O('     %-6s %-46s coverage %s' % (r.id, r.candidate[:46], fmt(r.coverage, 4)))
O.save()
print('   h13 complete: %d constructions' % len(D))
