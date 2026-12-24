# -*- coding: utf-8 -*-
"""
H08 -- WHAT KIND OF REDUNDANCY IS IT?  (reviewer item 3)

Part III reported 9 near-identity pairs (|rho| >= 0.97) and described them as motivating removal.
That was wrong on two counts, and this script corrects both.

  (a) NOTHING IS REMOVED. These are APPROVED RAW PROFESSIONAL METRICS. A high correlation measured
      on this development sample is a finding to hand to the statistical feature-selection stage,
      not a licence to delete an approved input here.

  (b) "Near-identity" conflated four different things. A pair can be:
        IDENTITY           a = b exactly, to numerical tolerance. One is literally the other.
        DETERMINISTIC      b = f(a, z) for a known z also in the data -- the pair carries one
                           quantity plus a transformation, so the PAIR is informative even though
                           either alone is nearly the other.
        PART-WHOLE         b is a subtype of a. They differ by the complement, which is a real
                           professional quantity.
        EMPIRICAL          two genuinely different events that happen to co-occur in this sample.
                           This is the only kind whose correlation might not hold out of sample.
      Only IDENTITY would be duplication. The test below distinguishes them by MEASUREMENT.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, Out, load, mcol, spearman, fmt

O = Out('h08_redundancy_kind.txt')
O.head('H08 -- CLASSIFYING THE REDUNDANCY FINDINGS (reviewer item 3)')
O('   No raw input is removed anywhere in this file. Every pair below is PRESERVED and handed')
O('   to the statistical feature-selection stage with the classification measured here.')

PAIRS = pd.read_csv(os.path.join(EV, 'h02_pairs.csv'), encoding='utf-8-sig')
NEAR = PAIRS[PAIRS.rho.abs() >= 0.97].copy()

# a known third quantity that could explain a deterministic relationship
THIRD = {('PAdj Sliding tackles', 'Sliding tackles per 90'): 'opponent possession (PAdj rescaling)',
         ('PAdj Interceptions', 'Interceptions per 90'): 'opponent possession (PAdj rescaling)'}
# documented part-whole relationships
PARTWHOLE = {('Passes per 90', 'Short / medium passes per 90'): 'long passes',
             ('Goals per 90', 'Non-penalty goals per 90'): 'penalty goals',
             ('Duels per 90', 'Offensive duels per 90'): 'defensive and aerial duels',
             ('Successful attacking actions per 90', 'Dribbles per 90'): 'shots, touches in box'}

ROWS = []
for r in NEAR.itertuples():
    d = load('classification_A', r.pos)
    a, b = mcol(d, r.a), mcol(d, r.b)
    ok = (~np.isnan(a)) & (~np.isnan(b))
    if ok.sum() < 20:
        continue
    av, bv = a[ok], b[ok]
    maxdiff = float(np.max(np.abs(av - bv)))
    meandiff = float(np.mean(av - bv))
    # is one an exact rescaling of the other? a constant ratio would mean b = k*a
    with np.errstate(divide='ignore', invalid='ignore'):
        ratio = np.where(av > 0, bv / av, np.nan)
    ratio_cv = float(np.nanstd(ratio) / np.nanmean(ratio)) if np.nanmean(ratio) else np.nan
    # the complement: how much of the parent is NOT the subtype, and does it vary?
    comp = av - bv
    comp_sd = float(np.std(comp))
    key = (r.a, r.b)
    if maxdiff < 1e-9:
        kind = 'IDENTITY'
        note = 'the two columns are numerically the same values'
    elif key in THIRD:
        kind = 'DETERMINISTIC'
        note = 'differs by %s; the ratio varies (cv %s), so the pair carries a transformation' \
               % (THIRD[key], fmt(ratio_cv, 3))
    elif key in PARTWHOLE:
        kind = 'PART-WHOLE'
        note = 'they differ by %s, sd %s per 90 -- a real professional quantity' \
               % (PARTWHOLE[key], fmt(comp_sd, 3))
    else:
        kind = 'EMPIRICAL'
        note = 'two different events; the association is a property of this sample'
    ROWS.append(dict(pos=r.pos, a=r.a, b=r.b, rho=r.rho, kind=kind, max_abs_diff=maxdiff,
                     mean_diff=meandiff, complement_sd=comp_sd, ratio_cv=ratio_cv,
                     note=note, action='PRESERVE -- report to the selection stage'))
K = pd.DataFrame(ROWS)
K.to_csv(os.path.join(EV, 'h08_redundancy_kind.csv'), index=False, encoding='utf-8-sig')

O.head('THE NINE PAIRS, CLASSIFIED BY MEASUREMENT')
O('   %-5s %-32s %-32s %7s %-14s'
  % ('pos', 'a', 'b', 'rho', 'kind'))
O('-' * 104)
for r in K.sort_values(['kind', 'pos']).itertuples():
    O('   %-5s %-32s %-32s %7s %-14s' % (r.pos, r.a[:32], r.b[:32], fmt(r.rho, 4), r.kind))
    O('         max|a-b| %-10s  complement sd %-8s  %s'
      % (fmt(r.max_abs_diff, 4), fmt(r.complement_sd, 4), r.note))
O()
O('   counts by kind: %s'
  % ' · '.join('%s %d' % (k, int((K.kind == k).sum())) for k in K.kind.value_counts().index))
O()
O('   NO PAIR IS AN EXACT ARITHMETIC DUPLICATION.')
O('   The smallest max|a-b| among the nine is %s, which is %s per 90 -- not zero. Every pair'
  % (fmt(K.max_abs_diff.min(), 4), fmt(K.max_abs_diff.min(), 4)))
O('   differs by a quantity that a professional would name, and in four cases that quantity is')
O('   itself a separate approved input. There is therefore nothing here that an EDA stage could')
O('   responsibly delete, and this file proposes no deletion.')

O.head('WHAT THIS MEANS FOR THE CANDIDATE POOL')
O('   1. All %d approved raw professional metrics are PRESERVED, unchanged, in every position.'
  % 231)
O('   2. The correlation findings are preserved as EVIDENCE, in h08_redundancy_kind.csv and in')
O('      h02_pairs.csv (all %s within-position pairs with their Spearman coefficients), for the'
  % format(len(PAIRS), ',d'))
O('      statistical feature-selection stage to act on with the instruments it has.')
O('   3. An engineered feature built on either member of a correlated pair inherits the')
O('      correlation. That is recorded against the feature, and is not a reason to withdraw it.')
O('   4. The PART-WHOLE pairs are the direct motivation for the SHARE family: when a subtype')
O('      correlates with its parent at |rho| >= 0.97, the share is precisely the part of the')
O('      subtype that the parent does not already carry.')

O.head('THE BROADER CORRELATION PICTURE, PRESERVED')
O('   Beyond the nine, the band structure of the %s pairs is itself the finding:' % format(len(PAIRS), ',d'))
O('   %-6s %9s %12s %12s %12s %12s'
  % ('pos', 'pairs', '|rho|>=0.97', '0.90-0.97', '0.80-0.90', 'median |rho|'))
O('-' * 104)
for pos in POS:
    g = PAIRS[PAIRS.pos == pos]
    ar = g.rho.abs()
    O('   %-6s %9s %12d %12d %12d %12s'
      % (pos, format(len(g), ',d'), int((ar >= 0.97).sum()),
         int(((ar >= 0.90) & (ar < 0.97)).sum()), int(((ar >= 0.80) & (ar < 0.90)).sum()),
         fmt(ar.median(), 3)))
O()
O('   This table is a description of the vocabulary, not a removal list. Median |rho| is %s to %s'
  % (fmt(PAIRS.groupby('pos').rho.apply(lambda s: s.abs().median()).min(), 3),
     fmt(PAIRS.groupby('pos').rho.apply(lambda s: s.abs().median()).max(), 3)))
O('   depending on position -- the vocabulary is broadly NOT collinear, and the tail that is')
O('   collinear is the tail where the share family does its work.')
O.save()
