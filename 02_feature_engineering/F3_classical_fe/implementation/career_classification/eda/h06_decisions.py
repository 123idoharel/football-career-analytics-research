# -*- coding: utf-8 -*-
"""
H06 -- THE DECISION TABLE.

Assembles h01-h04 into one decision per candidate feature, organised by position and information
category, each carrying its definition, its motivating relationship, its statistics and its limits.

THE DECISION RULE, STATED BEFORE IT IS APPLIED
  This is a CONSTRUCTION stage, so a candidate is not removed for a weak association. The only
  grounds on which a candidate is NOT constructed are:
    * arithmetic redundancy -- it restates a raw input that is already in the vocabulary;
    * undefinability -- it cannot be computed on an acceptable share of rows;
    * scope -- it would need a population reference, a percentile or career history.
  Everything else enters the pool with its evidence attached, and the later feature-selection stage
  decides what survives. Tiers order the pool by strength of construction evidence; they do not
  select it.

  A  replicated construction gain : associates with the outcome more strongly than its own best
                                    ingredient in 3 or more positions.
  B  position-specific gain       : the same in 1-2 positions, and established on some contrast.
  C  constructed on novelty       : weakly correlated with its own ingredients (it is a different
                                    quantity, not a weaker one) and established somewhere.
  D  in the pool, weak evidence   : definable and professionally meaningful; association recorded.
  R  do not construct             : redundant, undefinable, or out of scope.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, Out, fmt

O = Out('h06_decisions.txt')
O.head('H06 -- THE PART III DECISION TABLE')

P = pd.read_csv(os.path.join(EV, 'h03_pool.csv'), encoding='utf-8-sig')
A = pd.read_csv(os.path.join(EV, 'h03_candidate_summary.csv'), encoding='utf-8-sig')
X = pd.read_csv(os.path.join(EV, 'h04_interaction_pool.csv'), encoding='utf-8-sig')
XA = pd.read_csv(os.path.join(EV, 'h04_interaction_summary.csv'), encoding='utf-8-sig')
PR = pd.read_csv(os.path.join(EV, 'h02_pairs.csv'), encoding='utf-8-sig')

CAT = {'S': 'performance composition', 'V': 'performance volume x efficiency',
       'R': 'performance intensity', 'D': 'performance over expectation',
       'A': 'performance aggregate', 'E': 'exposure and availability',
       'M': 'economic', 'T': 'economic representation', 'X': 'conditional / cross-category'}

# ---------------------------------------------------------------- assemble
pool = pd.concat([P[P.coverage >= 0.50], X], ignore_index=True, sort=False)
rows = []
for cand, g in pool.groupby('candidate'):
    fam = g.family.iloc[0]
    # A POSITION counts as a construction gain only when the gain holds on AVERAGE across both
    # versions of that position. Version A is a subset of Version B, so agreement between them is
    # not independent replication (Part II 1.2) -- but a gain that appears in one version and
    # reverses in the other is noise, and must not be counted as if the position supported it.
    pg = g.groupby('pos').gain_dRS.mean()
    pos_gain = sorted(pg[pg > 0].index)
    est_cells = int(g.est_RS.sum() + g.est_ES.sum() + g.est_RE.sum())
    # 3 contrasts are assessed in each cell, so this is the denominator for `est_cells`.
    contrast_cells = 3 * len(g)
    # the "leading metric" interactions are TEMPLATES: the second factor is whichever metric leads
    # that cell, so one definition string would misrepresent them.
    is_template = 'leading metric' in cand
    defn = g.definition.iloc[0]
    if is_template:
        defn = ('%s  [TEMPLATE -- the second factor is the cell\'s own leading metric: %s]'
                % (defn.split(' x ')[0] + ' x <leading metric>',
                   '; '.join('%s/%s %s' % (r.version.replace('classification_', 'V'), r.pos,
                                           r.definition.split(' x ')[-1])
                             for r in g.itertuples())))
    est_es = int(g.est_ES.sum())
    nov = float(g.novelty.mean())
    gain = float(g.gain_dRS.mean())
    d = dict(candidate=cand, family=fam, category=CAT[fam],
             definition=defn, motivation=g.motivation.iloc[0],
             components=g.components.iloc[0], coverage=float(g.coverage.mean()),
             mean_absdRS=float(g.d_RS.abs().mean()), mean_absdES=float(g.d_ES.abs().mean()),
             best_component_dRS=float(g.best_component_dRS.mean()), mean_gain=gain,
             novelty=nov, positions_with_gain='|'.join(pos_gain),
             n_positions_with_gain=len(pos_gain), established_cells=est_cells,
             contrast_cells=contrast_cells, established_ES=est_es, cells=len(g),
             is_template=is_template)
    if fam == 'T':
        d['tier'] = 'D'
        d['tier_reason'] = ('rank statistics cannot assess a monotone transform; judged on linear '
                            'readability in h03.6 instead, where it helps 1 of 16 field-cells')
    elif len(pos_gain) >= 3:
        d['tier'] = 'A'
        d['tier_reason'] = ('beats its best ingredient on average in %d of the 4 positions (%s)'
                            % (len(pos_gain), ', '.join(pos_gain)))
    elif len(pos_gain) >= 1 and est_cells > 0:
        d['tier'] = 'B'
        d['tier_reason'] = ('beats its best ingredient on average in %s only; established on %d of '
                            'the %d contrast-cells assessed'
                            % (', '.join(pos_gain), est_cells, contrast_cells))
    elif nov >= 0.15 and est_cells > 0:
        d['tier'] = 'C'
        d['tier_reason'] = ('novelty %s -- weakly correlated with its own ingredients, so a '
                            'different quantity, not a weaker one; established on %d of the %d '
                            'contrast-cells assessed' % (fmt(nov, 3), est_cells, contrast_cells))
    else:
        d['tier'] = 'D'
        d['tier_reason'] = ('definable and professionally meaningful; association recorded, '
                            'nothing decided -- selection is a later stage')
    rows.append(d)
D = pd.DataFrame(rows)

# redundancy decisions from h02.1 -- these concern RAW inputs, not constructions
near = PR[PR.rho.abs() >= 0.97].copy()
for r in near.itertuples():
    D = pd.concat([D, pd.DataFrame([dict(
        candidate='R: drop %s where %s is present' % (r.b[:40], r.a[:40]),
        family='R', category='redundancy (raw inputs)',
        definition='no construction -- a representation decision on two existing raw inputs',
        motivation='h02.1 Spearman %s in %s -- the pair is one quantity recorded twice'
                   % (fmt(r.rho, 4), r.pos),
        components='%s; %s' % (r.a, r.b), coverage=np.nan, mean_absdRS=np.nan,
        mean_absdES=np.nan, best_component_dRS=np.nan, mean_gain=np.nan, novelty=np.nan,
        positions_with_gain=r.pos, n_positions_with_gain=0, established_cells=0,
        established_ES=0, cells=1, tier='R',
        tier_reason='|rho| >= 0.97 in %s -- collinear, not informative; flagged for the '
                    'selection stage, no construction proposed' % r.pos)])],
        ignore_index=True)

ORD = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'R': 4}
D['tier_order'] = D.tier.map(ORD)
D = D.sort_values(['tier_order', 'family', 'mean_gain'],
                  ascending=[True, True, False]).reset_index(drop=True)
D.insert(0, 'id', ['F%02d' % (i + 1) for i in range(len(D))])
D.drop(columns=['tier_order']).to_csv(os.path.join(EV, 'h06_decision_table.csv'),
                                      index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- print
O('   %d decisions. Tier counts: %s'
  % (len(D), ' · '.join('%s %d' % (t, int((D.tier == t).sum())) for t in 'ABCDR')))
O()
O('   by information category:')
for c, g in D.groupby('category'):
    O('     %-36s %3d decisions  (%s)'
      % (c, len(g), ' '.join('%s%d' % (t, int((g.tier == t).sum())) for t in 'ABCDR'
                             if (g.tier == t).sum())))

for tier, title in [('A', 'TIER A -- REPLICATED CONSTRUCTION GAIN'),
                    ('B', 'TIER B -- POSITION-SPECIFIC CONSTRUCTION GAIN'),
                    ('C', 'TIER C -- CONSTRUCTED ON NOVELTY, NOT ON EFFECT SIZE')]:
    g = D[D.tier == tier]
    O.head('%s  (%d)' % (title, len(g)))
    for r in g.itertuples():
        O('   %s  %s' % (r.id, r.candidate))
        O('        definition   %s' % r.definition)
        O('        category     %s' % r.category)
        O('        motivated by %s' % r.motivation)
        O('        evidence     mean |delta| R|S %s against best ingredient %s (gain %s);'
          % (fmt(r.mean_absdRS, 3), fmt(r.best_component_dRS, 3), fmt(r.mean_gain, 4)))
        O('                     |delta| E|S %s; novelty %s; coverage %s'
          % (fmt(r.mean_absdES, 3), fmt(r.novelty, 3), fmt(r.coverage, 4)))
        O('                     established on %d of the %d contrast-cells assessed (%d cells x 3'
          % (r.established_cells, r.contrast_cells, r.cells))
        O('                     contrasts), %d of those on Elite|Superstar'
          % r.established_ES)
        O('        decision     CONSTRUCT -- %s' % r.tier_reason)
        O()

g = D[D.tier == 'D']
O.head('TIER D -- IN THE POOL, ASSOCIATION RECORDED, NOTHING DECIDED  (%d)' % len(g))
O('   These are definable, professionally meaningful quantities whose association with the')
O('   outcome is weak or whose statistic cannot assess them. Under the brief they are RETAINED:')
O('   a construction stage does not delete a meaningful quantity for a small effect size, and the')
O('   selection stage has the instruments to judge them that this stage does not.')
O()
O('   %-6s %-42s %-30s %8s %8s %8s'
  % ('id', 'candidate', 'category', 'mn|dRS|', 'gain', 'novelty'))
O('-' * 104)
for r in g.itertuples():
    O('   %-6s %-42s %-30s %8s %8s %8s'
      % (r.id, r.candidate[:42], r.category[:30], fmt(r.mean_absdRS, 3), fmt(r.mean_gain, 4),
         fmt(r.novelty, 3)))

g = D[D.tier == 'R']
O.head('TIER R -- REDUNDANCY AMONG RAW INPUTS, NO CONSTRUCTION PROPOSED  (%d)' % len(g))
O('   These are not features to build. They are pairs of APPROVED RAW INPUTS that record one')
O('   quantity twice, found in h02.1. They are reported because an engineered feature built on')
O('   either member of such a pair inherits the duplication, and because dropping one member is a')
O('   representation decision the selection stage should take knowingly.')
O()
for r in g.itertuples():
    O('   %-6s %s' % (r.id, r.candidate))
    O('          %s' % r.motivation)

# ---------------------------------------------------------------- per position
O.head('THE SAME DECISIONS ORGANISED BY POSITION')
O('   A construction decision is position-specific wherever the gain is. This table says, for each')
O('   position, which candidates beat their own ingredients THERE.')
O()
for pos in POS:
    sub = pool[(pool.pos == pos) & (pool.gain_dRS > 0)]
    sub = sub.reindex(sub.gain_dRS.sort_values(ascending=False).index)
    O('   %s -- %d candidate-cells beat their best ingredient (of %d assessed):'
      % (pos, len(sub), int((pool.pos == pos).sum())))
    seen = set()
    for r in sub.itertuples():
        if r.candidate in seen:
            continue
        seen.add(r.candidate)
        O('     %-46s gain %8s   novelty %6s   %s'
          % (r.candidate[:46], fmt(r.gain_dRS, 4), fmt(r.novelty, 3),
             'est.' if (r.est_RS or r.est_ES or r.est_RE) else ''))
        if len(seen) >= 12:
            break
    O()

O.head('WHAT IS NOT PROPOSED, AND WHY')
O('   1. Anything needing a population reference -- percentiles, z-scores, cohort means, an')
O('      average of standardised metrics. Out of scope by the approved RAW methodology.')
O('   2. Anything needing career history -- prior seasons, trajectories, cumulative totals.')
O('      Out of scope for single-season classification.')
O('   3. Binned, thresholded or top-band indicators. Part II measured these: quartile indicators')
O('      predict WORSE in 58 of 64 leading metric-cells. This is a measured negative result about')
O('      functional form, not a judgement about any individual feature.')
O('   4. Cluster or player-type memberships. Part II: silhouette 0.195-0.281, a continuum, and 0')
O('      of 24 distinctiveness contrasts established. There are no types to encode.')
O('   5. A general bend-aware family. h01.2 shows that once the bin-count bias is removed, only')
O('      22 of 462 metric-cells retain non-monotone structure above 0.02, concentrated in')
O('      forwards. Bend-aware candidates are not proposed wholesale.')
O('   6. `prevented goals` as a GK construction. It is ALREADY a raw input (rho 0.9995 with')
O('      xG against minus conceded). Part II D18 is withdrawn.')
O.save()
print('   decision table -> h06_decision_table.csv  (%d rows)' % len(D))
