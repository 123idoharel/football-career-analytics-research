# -*- coding: utf-8 -*-
"""
J03 -- PER-CANDIDATE EMPIRICAL EVIDENCE, BY POSITION AND VERSION

The reviewer requires four elements for every candidate. Two of them are arguments and two are
measurements; this file produces the measurements.

  element 1, THE OBSERVED RELATIONSHIP THAT MOTIVATED THE CONSTRUCTION
      3.1 measures the relationship BETWEEN THE CONSTITUENTS -- their correlation, and for
          volume/efficiency pairs whether volume and success rate move together at all. A product
          or a share is motivated when the constituents are NOT redundant with each other, because
          then neither alone describes the player.

  element 4, THE EVIDENCE THE CONSTRUCTED FEATURE EXHIBITS
      3.2 class-by-class group summaries across Regular / Elite / Superstar
      3.3 effect sizes with bootstrap intervals on all three contrasts, with sample sizes,
          direction, coverage, and a minimum-detectable-effect floor so that a null result can be
          told apart from an underpowered one.

Multiplicity is handled with Benjamini-Hochberg FDR within each (version, position, contrast)
family. `established` is a SCREENING device, not a confirmatory test, and the proposal says so
wherever it uses the word.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, Out, load, mcol, fmt, CONTRASTS, delta_ci_p, bh_fdr,
                   min_detectable_delta, spearman)
from _c44 import SPECS, BY_ID, VOLEFF, SHARES, definable, build_cell, CAT_NAME

O = Out('j03_evidence.txt')
O.head('J03 -- PER-CANDIDATE EVIDENCE BY POSITION AND VERSION')

# ---------------------------------------------------------------- 3.1 the constituents
O.head('3.1 THE RELATIONSHIP BETWEEN THE CONSTITUENTS -- WHY A COMBINATION AT ALL')
O('   A combination is motivated when its parts are NOT saying the same thing. If volume and')
O('   success rate were strongly correlated, their product would be a louder version of either; if')
O('   they are weakly or negatively related, the product carries information neither has.')
O()
O('   %-6s %-30s %-4s %-4s %8s %10s %10s'
  % ('id', 'constituent pair', 'ver', 'pos', 'n', 'rho', 'reading'))
O('-' * 112)
# EVERY two-component candidate, not only the shares and the volume/efficiency pairs. Element 1 of
# the reviewer's four is required for ALL 44, and a candidate whose parts were never compared has
# no measured motivation to show.
CC = []
PAIRS2 = [(sp['id'], sp['name'], sp['comps'][0], sp['comps'][1])
          for sp in SPECS if len(sp['comps']) == 2 and 'pos_list' not in sp['comps']]
for cid, nm, a, b in PAIRS2:
    s = BY_ID[cid]
    for ver in VER:
        for pos in POS:
            if not definable(s, ver, pos):
                continue
            d = load(ver, pos)
            av, bv = mcol(d, a), mcol(d, b)
            ok = np.isfinite(av) & np.isfinite(bv)
            if ok.sum() < 40:
                continue
            rho = spearman(av[ok], bv[ok])
            CC.append(dict(id=cid, name=nm, left=a, right=b, version=ver, pos=pos,
                           n=int(ok.sum()), rho=rho))
CCD = pd.DataFrame(CC)
CCD.to_csv(os.path.join(EV, 'j03_constituents.csv'), index=False, encoding='utf-8-sig')
for (cid, nm), g in CCD.groupby(['id', 'name']):
    rd = ('parts are near-substitutes' if abs(g.rho.mean()) > 0.7 else
          'parts are independent' if abs(g.rho.mean()) < 0.3 else 'parts partly overlap')
    O('   %-6s %-30s %-4s %-4s %8d %10s %10s'
      % (cid, nm[:30], 'all', 'all', int(g.n.sum()), fmt(g.rho.mean(), 3), rd))
O()
O('   mean |rho| over all constituent pairs : %s' % fmt(CCD.rho.abs().mean(), 3))
O('   pairs whose constituents are near-substitutes (|rho| > 0.7) : %d of %d candidates'
  % (int(CCD.groupby('id').rho.mean().abs().gt(0.7).sum()), CCD.id.nunique()))

# ---------------------------------------------------------------- 3.2 group summaries
O.head('3.2 GROUP SUMMARIES ACROSS REGULAR / ELITE / SUPERSTAR')
GS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        B = build_cell(d, ver, pos)
        for cid, v in B.items():
            row = dict(id=cid, name=BY_ID[cid]['name'], cat=BY_ID[cid]['cat'], version=ver,
                       pos=pos, coverage=float(np.mean(np.isfinite(v))))
            for cl in ['Regular', 'Elite', 'Superstar']:
                m = d.final_class.eq(cl).values & np.isfinite(v)
                row['n_%s' % cl] = int(m.sum())
                row['med_%s' % cl] = float(np.median(v[m])) if m.sum() else np.nan
                row['mean_%s' % cl] = float(np.mean(v[m])) if m.sum() else np.nan
            GS.append(row)
GSD = pd.DataFrame(GS)
GSD.to_csv(os.path.join(EV, 'j03_group_summaries.csv'), index=False, encoding='utf-8-sig')
O('   written to j03_group_summaries.csv -- %d candidate-cells, medians and means for all three'
  % len(GSD))
O('   classes with their own sample sizes. A sample of the monotone ones (median rising or falling')
O('   across all three classes), which is the pattern a single-direction association implies:')
O()
mono_up = GSD[(GSD.med_Elite > GSD.med_Regular) & (GSD.med_Superstar > GSD.med_Elite)]
mono_dn = GSD[(GSD.med_Elite < GSD.med_Regular) & (GSD.med_Superstar < GSD.med_Elite)]
O('   monotone RISING  across Regular -> Elite -> Superstar : %d of %d cells'
  % (len(mono_up), len(GSD)))
O('   monotone FALLING across Regular -> Elite -> Superstar : %d of %d cells'
  % (len(mono_dn), len(GSD)))
O('   NON-MONOTONE (Elite above or below both)              : %d of %d cells'
  % (len(GSD) - len(mono_up) - len(mono_dn), len(GSD)))
O()
nm_ = len(GSD) - len(mono_up) - len(mono_dn)
O('   READ THAT LAST ROW CAREFULLY AND DO NOT OVERSTATE IT. %d of %d cells (%.0f%%) are NOT'
  % (nm_, len(GSD), 100.0 * nm_ / len(GSD)))
O('   monotone across the three classes -- a large minority, not a majority. %d cells (%.0f%%) DO'
  % (len(mono_up) + len(mono_dn), 100.0 * (len(mono_up) + len(mono_dn)) / len(GSD)))
O('   move in one direction throughout.')
O()
O('   What this supports is a WEAKER claim than Part II\'s ELITE-STEP finding, and only that one:')
O('   a substantial share of these constructions do not order the three classes, so a candidate')
O('   justified solely on a Regular-vs-Superstar contrast may well be flat across the middle')
O('   class. It is a reason to read the Regular|Elite and Elite|Superstar columns in 3.3 rather')
O('   than a finding about the vocabulary as a whole. Note also that a median can be non-monotone')
O('   from sampling noise alone at these class sizes -- the Superstar count is often under 20 --')
O('   so this count is descriptive and carries no interval.')

# ---------------------------------------------------------------- 3.3 effect sizes
O.head('3.3 EFFECT SIZES ON ALL THREE CONTRASTS, WITH INTERVALS AND A POWER FLOOR')
O('   delta  Cliff\'s delta, with a 1000-sample percentile bootstrap interval')
O('   mde    the smallest |delta| this cell could detect at alpha = 0.05 given its sample sizes.')
O('          A |delta| below mde is an UNDERPOWERED NULL, not evidence of no relationship.')
O()
ES = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        B = build_cell(d, ver, pos)
        for cid, v in B.items():
            for ca, cb in CONTRASTS:
                ma = d.final_class.eq(ca).values & np.isfinite(v)
                mb = d.final_class.eq(cb).values & np.isfinite(v)
                if ma.sum() < 5 or mb.sum() < 5:
                    continue
                st = delta_ci_p(v[mb], v[ma])
                dd, lo, hi, p = st['delta'], st['lo'], st['hi'], st['p']
                ES.append(dict(id=cid, name=BY_ID[cid]['name'], cat=BY_ID[cid]['cat'],
                               version=ver, pos=pos, contrast='%s|%s' % (ca[:3], cb[:3]),
                               n_a=int(ma.sum()), n_b=int(mb.sum()), delta=dd, lo=lo, hi=hi, p=p,
                               mde=min_detectable_delta(int(ma.sum()), int(mb.sum())),
                               coverage=float(np.mean(np.isfinite(v)))))
ESD = pd.DataFrame(ES)
ESD['q'] = np.nan
for key, g in ESD.groupby(['version', 'pos', 'contrast']):
    ESD.loc[g.index, 'q'] = bh_fdr(g.p.values)
ESD['established'] = (ESD.q < 0.05) & ((ESD.lo > 0) | (ESD.hi < 0))
ESD['powered'] = ESD.delta.abs() >= ESD.mde
ESD.to_csv(os.path.join(EV, 'j03_effect_sizes.csv'), index=False, encoding='utf-8-sig')

O('   candidate-cell-contrasts measured : %d' % len(ESD))
for c in sorted(ESD.contrast.unique()):
    g = ESD[ESD.contrast == c]
    O('     %-10s %5d tests · established %4d · underpowered nulls %4d · median mde %s'
      % (c, len(g), int(g.established.sum()),
         int((~g.powered & ~g.established).sum()), fmt(g.mde.median(), 3)))
O()
O('   THE STRONGEST ESTABLISHED ASSOCIATIONS (|delta| with q < 0.05 and an interval excluding 0):')
O('   %-6s %-30s %-4s %-4s %-10s %7s %7s %9s %16s'
  % ('id', 'candidate', 'ver', 'pos', 'contrast', 'n_a', 'n_b', 'delta', '[95% CI]'))
O('-' * 112)
top = ESD[ESD.established].reindex(
    ESD[ESD.established].delta.abs().sort_values(ascending=False).index).head(28)
for r in top.itertuples():
    O('   %-6s %-30s %-4s %-4s %-10s %7d %7d %9s [%6s,%6s]'
      % (r.id, r.name[:30], r.version[-1], r.pos, r.contrast, r.n_a, r.n_b, fmt(r.delta, 3),
         fmt(r.lo, 3), fmt(r.hi, 3)))

O.head('3.4 PER-CANDIDATE SUMMARY -- THE ROW THE PROPOSAL QUOTES')
AG = ESD.groupby(['id', 'name', 'cat']).agg(
    cells=('id', 'size'), coverage=('coverage', 'mean'),
    est=('established', 'sum'), powered=('powered', 'sum'),
    max_abs_delta=('delta', lambda s: float(s.abs().max())),
    mean_delta_RS=('delta', 'mean')).reset_index()
rs = ESD[ESD.contrast == 'Reg|Sup'].groupby('id').agg(
    delta_RS=('delta', 'mean'), est_RS=('established', 'sum'), cells_RS=('id', 'size'))
AG = AG.merge(rs, left_on='id', right_index=True, how='left')
es = ESD[ESD.contrast == 'Eli|Sup'].groupby('id').agg(est_ES=('established', 'sum'))
AG = AG.merge(es, left_on='id', right_index=True, how='left')
AG = AG.sort_values(['cat', 'id'])
AG.to_csv(os.path.join(EV, 'j03_by_candidate.csv'), index=False, encoding='utf-8-sig')
O('   %-6s %-32s %-4s %7s %9s %10s %10s %9s'
  % ('id', 'candidate', 'cat', 'cells', 'coverage', 'delta R|S', 'established', 'of which E|S'))
O('-' * 112)
for r in AG.itertuples():
    O('   %-6s %-32s %-4d %7d %9s %10s %6d/%-4d %9d'
      % (r.id, r.name[:32], r.cat, r.cells, fmt(r.coverage, 4), fmt(r.delta_RS, 3),
         r.est, r.cells, int(r.est_ES) if r.est_ES == r.est_ES else 0))
O()
O('   established counts are a SCREEN, not a confirmatory test: the grid is %d tests and the FDR'
  % len(ESD))
O('   procedure controls the expected false-discovery proportion, not the family-wise error rate.')
O.save()
print('   j03 complete: %d effect sizes' % len(ESD))
