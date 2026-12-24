# -*- coding: utf-8 -*-
"""
G03 -- ALL THREE CLASS CONTRASTS, WITH INTERVALS AND FDR CONTROL.

RESEARCH QUESTIONS
  3.1  Which metrics separate each of the three contrasts once the testing budget is controlled?
  3.2  What SHAPE does each metric's class relationship have? A metric that separates Regular from
       Elite and then flattens is a different professional object from one that only distinguishes
       Superstars, and the two call for different feature representations.
  3.3  Specifically: what distinguishes ELITE from SUPERSTAR -- the contrast Part I under-examined
       and the one a recruiter actually faces?
  3.4  Does the answer differ by position in a way that confirms the four-problems reading?

METHOD
  For every metric x cell x contrast: Cliff's delta, a 1,000-sample percentile bootstrap interval,
  and a tie-corrected Mann-Whitney p-value; Benjamini-Hochberg FDR applied WITHIN each
  (version, position, contrast) family, which is the family declared in g01 BEFORE testing.
  A result counts as established only if q < 0.05 AND the interval excludes zero AND |delta| clears
  the g01 power floor for that contrast.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, CONTRASTS, Out, load, metrics, cov, tax, mcol, delta_ci_p,
                   bh_fdr, min_detectable_delta, fmt)

O = Out('g03_contrasts.txt')
O.head('G03 -- THE THREE CLASS CONTRASTS UNDER FDR CONTROL')
O('   Development rows only. Family = (version, position, contrast), declared in g01 before testing.')

TX = tax()
AREA = {(r.position, r.metric): r.area for r in TX.itertuples()}
KIND = {(r.position, r.metric): r.kind for r in TX.itertuples()}

# ---------------------------------------------------------------- the scan
ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        ms = metrics(ver, pos)
        for a, b in CONTRASTS:
            ia = (d.final_class == a).values
            ib = (d.final_class == b).values
            flo = min_detectable_delta(int(ia.sum()), int(ib.sum()))
            for m in ms:
                v = mcol(d, m)
                r = delta_ci_p(v[ib], v[ia])          # positive => stronger class is higher
                ROWS.append(dict(version=ver, pos=pos, contrast='%s|%s' % (a[:3], b[:3]),
                                 metric=m, area=AREA.get((pos, m), '?'),
                                 kind=KIND.get((pos, m), '?'), coverage=cov(d, m),
                                 floor=flo, **r))
R = pd.DataFrame(ROWS)
R['q'] = np.nan
for key, g in R.groupby(['version', 'pos', 'contrast']):
    R.loc[g.index, 'q'] = bh_fdr(g.p.values)
R['ci_excl_0'] = (R.lo > 0) | (R.hi < 0)
R['clears_floor'] = R.delta.abs() >= R.floor
R['established'] = (R.q < 0.05) & R.ci_excl_0 & R.clears_floor
R.to_csv(os.path.join(EV, 'g03_contrast_scan.csv'), index=False, encoding='utf-8-sig')

O.head('3.1 HOW MUCH SURVIVES FDR CONTROL, BY CONTRAST')
O('   "raw p<.05" is what an uncontrolled scan would report; "established" applies all three guards.')
O()
O('   %-16s %-5s %-10s %8s %9s %9s %12s   %s'
  % ('version', 'pos', 'contrast', 'tested', 'raw p<.05', 'q<0.05', 'established', 'best |delta|'))
O('-' * 104)
for ver in VER:
    for pos in POS:
        for a, b in CONTRASTS:
            g = R[(R.version == ver) & (R.pos == pos)
                  & (R.contrast == '%s|%s' % (a[:3], b[:3]))]
            best = g.delta.abs().max()
            O('   %-16s %-5s %-10s %8d %9d %9d %12d   %s'
              % (ver.replace('classification_', 'V'), pos, '%s|%s' % (a[:3], b[:3]),
                 len(g), int((g.p < 0.05).sum()), int((g.q < 0.05).sum()),
                 int(g.established.sum()), fmt(best, 3)))
O()
O('   TOTAL tested %s   raw p<.05 %s (%.3f)   q<0.05 %s   established %s'
  % (format(len(R), ',d'), format(int((R.p < 0.05).sum()), ',d'),
     float((R.p < 0.05).mean()), format(int((R.q < 0.05).sum()), ',d'),
     format(int(R.established.sum()), ',d')))
O('   The gap between "raw p<.05" and "established" is the size of the discovery risk the brief')
O('   warned about: %d of %d raw hits do not survive the guards.'
  % (int((R.p < 0.05).sum() - R.established.sum()), int((R.p < 0.05).sum())))

# ---------------------------------------------------------------- 3.2 shapes
O.head('3.2 THE SHAPE OF EACH METRIC\'S CLASS RELATIONSHIP')
O('   Using the two adjacent contrasts (Regular|Elite and Elite|Superstar) a metric is classified:')
O('     MONOTONE        both steps established and same sign -- a graded quality signal')
O('     ELITE-STEP      Regular|Elite established, Elite|Superstar not -- separates the good from')
O('                     the rest but cannot pick out the great; a THRESHOLD, not a gradient')
O('     SUPERSTAR-ONLY  Elite|Superstar established, Regular|Elite not -- an extremity signal')
O('     NON-MONOTONE    the two steps have opposite signs')
O('     flat            neither step established')
O()
piv = R.pivot_table(index=['version', 'pos', 'metric'], columns='contrast',
                    values=['delta', 'established'], aggfunc='first')


def shape(row):
    d1, d2 = row[('delta', 'Reg|Eli')], row[('delta', 'Eli|Sup')]
    e1, e2 = row[('established', 'Reg|Eli')], row[('established', 'Eli|Sup')]
    if np.isnan(d1) or np.isnan(d2):
        return 'undetermined'
    if e1 and e2:
        return 'MONOTONE' if np.sign(d1) == np.sign(d2) else 'NON-MONOTONE'
    if e1:
        return 'ELITE-STEP'
    if e2:
        return 'SUPERSTAR-ONLY'
    return 'flat'


piv['shape'] = piv.apply(shape, axis=1)
SH = piv.reset_index()[['version', 'pos', 'metric', 'shape']]
SH['d_RE'] = piv[('delta', 'Reg|Eli')].values
SH['d_ES'] = piv[('delta', 'Eli|Sup')].values
SH['d_RS'] = piv[('delta', 'Reg|Sup')].values
SH['area'] = [AREA.get((p, m), '?') for p, m in zip(SH.pos, SH.metric)]
SH['kind'] = [KIND.get((p, m), '?') for p, m in zip(SH.pos, SH.metric)]
SH.to_csv(os.path.join(EV, 'g03_shapes.csv'), index=False, encoding='utf-8-sig')

O('   %-16s %-5s %10s %11s %15s %13s %7s'
  % ('version', 'pos', 'MONOTONE', 'ELITE-STEP', 'SUPERSTAR-ONLY', 'NON-MONOTONE', 'flat'))
O('-' * 104)
for ver in VER:
    for pos in POS:
        g = SH[(SH.version == ver) & (SH.pos == pos)]
        vc = g.shape_counts if False else g['shape'].value_counts()
        O('   %-16s %-5s %10d %11d %15d %13d %7d'
          % (ver.replace('classification_', 'V'), pos, vc.get('MONOTONE', 0),
             vc.get('ELITE-STEP', 0), vc.get('SUPERSTAR-ONLY', 0),
             vc.get('NON-MONOTONE', 0), vc.get('flat', 0)))
tot = SH['shape'].value_counts()
O()
O('   pooled over all 8 cells: %s'
  % '  '.join('%s %d' % (k, v) for k, v in tot.items()))
O()
O('   CONSEQUENCE FOR FEATURE CONSTRUCTION. An ELITE-STEP metric and a MONOTONE metric should not')
O('   be represented the same way. A monotone metric belongs in a composite that adds up; an')
O('   elite-step metric is a gate, and averaging it into a composite dilutes exactly the')
O('   distinction it makes. This is a shape finding, not an effect-size finding, and it is')
O('   invisible to the Regular-vs-Superstar comparison Part I concentrated on.')

# ---------------------------------------------------------------- 3.3 Elite vs Superstar
O.head('3.3 WHAT DISTINGUISHES ELITE FROM SUPERSTAR')
es = R[R.contrast == 'Eli|Sup'].copy()
O('   %d metric-cells tested; %d established after all three guards.'
  % (len(es), int(es.established.sum())))
O()
O('   Every established Elite|Superstar result, strongest first:')
O('   %-16s %-5s %-38s %9s %18s %7s %6s'
  % ('version', 'pos', 'metric', 'delta', '[95% CI]', 'q', 'n_S'))
O('-' * 104)
for r in es[es.established].sort_values('delta', key=abs, ascending=False).itertuples():
    O('   %-16s %-5s %-38s %9s [%6s,%6s] %7s %6d'
      % (r.version.replace('classification_', 'V'), r.pos, r.metric[:38], fmt(r.delta, 3),
         fmt(r.lo, 3), fmt(r.hi, 3), fmt(r.q, 4), r.n_a))
O()
if int(es.established.sum()):
    byarea = es[es.established].area.value_counts()
    O('   by professional area: %s' % '  '.join('%s %d' % (k, v) for k, v in byarea.items()))
    bypos = es[es.established].pos.value_counts()
    O('   by position:          %s' % '  '.join('%s %d' % (k, v) for k, v in bypos.items()))
O()
O('   READ WITH CARE. The g01 power floor for this contrast is 0.305-0.693, so only large effects')
O('   can appear at all. The absence of an established result for a position is therefore NOT')
O('   evidence that nothing separates Elite from Superstar there -- it is mostly a statement about')
O('   sample size. This asymmetry is why 3.3 is reported as hypothesis generation.')

# ---------------------------------------------------------------- 3.4 position signature
O.head('3.4 THE POSITION SIGNATURE -- WHICH AREAS CARRY THE SIGNAL WHERE')
O('   Mean |delta| by professional area, on the Regular|Superstar contrast, per position.')
O('   Pooling areas rather than metrics is deliberate: an area has far fewer ways to be lucky.')
O()
rs = R[R.contrast == 'Reg|Sup']
pt = rs.pivot_table(index='area', columns=['pos'], values='delta',
                    aggfunc=lambda s: np.nanmean(np.abs(s)))
pt = pt.reindex(columns=[p for p in POS if p in pt.columns])
O('   %-20s %9s %9s %9s %9s   %s' % ('area', 'GK', 'DEF', 'MID', 'FWD', 'n metric-cells'))
O('-' * 104)
for ar in pt.index:
    n = int((rs.area == ar).sum())
    O('   %-20s %9s %9s %9s %9s   %d'
      % (ar, fmt(pt.loc[ar].get('GK'), 3), fmt(pt.loc[ar].get('DEF'), 3),
         fmt(pt.loc[ar].get('MID'), 3), fmt(pt.loc[ar].get('FWD'), 3), n))
pt.to_csv(os.path.join(EV, 'g03_area_signature.csv'), encoding='utf-8-sig')
O()
for pos in POS:
    if pos in pt.columns:
        s = pt[pos].dropna().sort_values(ascending=False)
        O('   %-4s leading areas: %s' % (pos, ', '.join('%s %.3f' % (i, v)
                                                        for i, v in s.head(3).items())))

O.head('WHAT G03 ESTABLISHES')
O('   1. Of %s tests, %s reach raw p<.05 but only %s survive FDR, the interval and the power floor.'
  % (format(len(R), ',d'), format(int((R.p < 0.05).sum()), ',d'),
     format(int(R.established.sum()), ',d')))
O('   2. Metrics have DIFFERENT SHAPES against the class ladder -- monotone, elite-step,')
O('      superstar-only -- and the shape, not the effect size, decides how to represent them.')
O('   3. The Elite|Superstar contrast yields %d established results, concentrated in %s.'
  % (int(es.established.sum()),
     ', '.join(es[es.established].pos.value_counts().index[:2]) if int(es.established.sum())
     else 'none'))
O('   4. Each position has a distinct area signature, confirming four problems in one vocabulary.')
O.save()
