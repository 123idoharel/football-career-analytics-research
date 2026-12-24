# -*- coding: utf-8 -*-
"""
G01 -- WHAT CAN HONESTLY BE LEARNED FROM THIS SAMPLE, AND WHAT CLUB TIER ADDS.

RESEARCH QUESTIONS
  1.1  How large is each of the THREE class contrasts, not just Superstar-vs-Regular? The
       Elite-vs-Superstar contrast is the one the brief asks to stop neglecting, and its size
       decides whether anything found there can be believed.
  1.2  What is the smallest effect this sample could detect at each contrast? Any reported finding
       below that floor is noise dressed as a result.
  1.3  How much of the evidence in Version A and Version B is independent? Part I established that
       every A player is in B. If the same player supplies a finding twice, agreement between
       versions is not replication.
  1.4  What does Club Tier look like inside these cells -- coverage, distribution, and its
       relationship to League Tier? Does it carry information League Tier does not?
  1.5  What is the multiple-comparison budget of this investigation?

MOTIVATION
  Part I reported effect sizes without intervals. At 7-34 Superstars per cell a large delta is
  compatible with no effect at all, so this stage puts a floor under every later claim and states
  the budget before any test is run.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, CLASSES, CONTRASTS, CTX_LEAGUE, Out, load, valid, cov,
                   min_detectable_delta, boot_delta, metrics, spearman, fmt)

O = Out('g01_foundation.txt')
O.head('G01 -- SAMPLE, POWER, VERSION INDEPENDENCE AND CLUB TIER')
O('   Development observations only. The test split is never read.')

# ---------------------------------------------------------------- 1.1 contrast sizes
O.head('1.1 THE THREE CLASS CONTRASTS, BY CELL')
O('   Part I concentrated on Regular-vs-Superstar. The brief asks for all three. Elite-vs-Superstar')
O('   is the contrast a scout actually faces -- telling a very good player from a great one.')
O()
ROWS = []
O('   %-16s %-5s %7s %8s %7s %10s   %s'
  % ('version', 'pos', 'n', 'Regular', 'Elite', 'Superstar', 'class shares'))
O('-' * 104)
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        vc = d.final_class.value_counts()
        n = len(d)
        cnt = {c: int(vc.get(c, 0)) for c in CLASSES}
        O('   %-16s %-5s %7s %8d %7d %10d   %s'
          % (ver.replace('classification_', 'V'), pos, format(n, ',d'),
             cnt['Regular'], cnt['Elite'], cnt['Superstar'],
             ' / '.join('%.3f' % (cnt[c] / n) for c in CLASSES)))
        for a, b in CONTRASTS:
            ROWS.append(dict(version=ver, pos=pos, contrast='%s|%s' % (a[:3], b[:3]),
                             n_a=cnt[a], n_b=cnt[b], n_pair=cnt[a] + cnt[b],
                             mdd=min_detectable_delta(cnt[a], cnt[b])))
C = pd.DataFrame(ROWS)
C.to_csv(os.path.join(EV, 'g01_contrasts.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 1.2 power floor
O.head('1.2 THE SMALLEST DETECTABLE EFFECT -- THE FLOOR UNDER EVERY LATER CLAIM')
O('   Minimum |Cliff\'s delta| detectable at 80% power, two-sided, alpha = 0.05, for each contrast.')
O('   A delta below this value cannot be distinguished from zero IN THIS SAMPLE, however large it')
O('   looks. Read it as: "effects smaller than this are not findings".')
O()
P = C.pivot_table(index=['version', 'pos'], columns='contrast', values='mdd')
N = C.pivot_table(index=['version', 'pos'], columns='contrast', values='n_pair')
O('   %-16s %-5s | %-22s | %-22s | %-22s'
  % ('version', 'pos', 'Reg|Eli  (n, floor)', 'Eli|Sup  (n, floor)', 'Reg|Sup  (n, floor)'))
O('-' * 104)
for (ver, pos) in P.index:
    cells = []
    for k in ['Reg|Eli', 'Eli|Sup', 'Reg|Sup']:
        cells.append('%5s   %.3f' % (format(int(N.loc[(ver, pos), k]), ',d'),
                                     P.loc[(ver, pos), k]))
    O('   %-16s %-5s | %-22s | %-22s | %-22s'
      % (ver.replace('classification_', 'V'), pos, cells[0], cells[1], cells[2]))
O()
O('   READ THIS: the Elite|Superstar floor is %.3f-%.3f across cells, against %.3f-%.3f for'
  % (C[C.contrast == 'Eli|Sup'].mdd.min(), C[C.contrast == 'Eli|Sup'].mdd.max(),
     C[C.contrast == 'Reg|Sup'].mdd.min(), C[C.contrast == 'Reg|Sup'].mdd.max()))
O('   Regular|Superstar. The contrast the brief asks us to examine is also the weakest-powered one.')
O('   Everything reported on it in g03 is therefore interval-first, and single-cell results there')
O('   are treated as hypotheses, not findings.')

# ---------------------------------------------------------------- 1.3 version independence
O.head('1.3 HOW INDEPENDENT ARE VERSION A AND VERSION B?')
O('   Part I: every Version A player appears in Version B. If a finding replicates across versions')
O('   on the SAME players, that is not independent replication -- it is the same evidence counted')
O('   twice under a different label rule. This quantifies the double-counting.')
O()
OV = []
O('   %-5s %9s %9s %9s %9s %12s   %s'
  % ('pos', 'n_A', 'n_B', 'shared', 'A in B', 'label change', 'class moves on shared players'))
O('-' * 104)
for pos in POS:
    a = load('classification_A', pos)[['pid', 'final_class']].rename(
        columns={'final_class': 'cls_A'})
    b = load('classification_B', pos)[['pid', 'final_class']].rename(
        columns={'final_class': 'cls_B'})
    j = a.merge(b, on='pid', how='inner')
    moved = (j.cls_A != j.cls_B)
    mv = j[moved].groupby(['cls_A', 'cls_B']).size().sort_values(ascending=False)
    top = '; '.join('%s->%s %d' % (k[0][:3], k[1][:3], v) for k, v in mv.head(3).items())
    O('   %-5s %9s %9s %9s %9.4f %12.4f   %s'
      % (pos, format(len(a), ',d'), format(len(b), ',d'), format(len(j), ',d'),
         len(j) / len(a), float(moved.mean()), top))
    OV.append(dict(pos=pos, n_A=len(a), n_B=len(b), shared=len(j), a_in_b=len(j) / len(a),
                   label_change_rate=float(moved.mean())))
pd.DataFrame(OV).to_csv(os.path.join(EV, 'g01_version_overlap.csv'), index=False,
                        encoding='utf-8-sig')
O()
O('   CONSEQUENCE, applied throughout this stage: agreement between A and B is reported as')
O('   CONSISTENCY UNDER A LABEL-RULE CHANGE, never as out-of-sample replication. The independent')
O('   axes of replication available here are POSITION (four disjoint player sets) and the')
O('   cross-validation repeats -- not version.')

# ---------------------------------------------------------------- 1.4 Club Tier
O.head('1.4 CLUB TIER INSIDE THESE EIGHT CELLS')
O('   Club Tier is new in v3.1 of the shared layer. RETROSPECTIVE BY CONSTRUCTION: it is averaged')
O('   over a window centred on the observed season and including the subsequent season, so it')
O('   describes the club\'s standing rather than forecasting it. Every finding that rests on it')
O('   below carries that caveat.')
O()
CT = []
O('   %-16s %-5s %9s %9s   %s'
  % ('version', 'pos', 'coverage', 'distinct', 'club_tier distribution 1 / 2 / 3 / 4'))
O('-' * 104)
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        m = valid(d, 'club_tier')
        vc = d.loc[m, 'club_tier'].value_counts()
        tot = int(m.sum())
        O('   %-16s %-5s %9.4f %9d   %s'
          % (ver.replace('classification_', 'V'), pos, cov(d, 'club_tier'),
             int(d.loc[m, 'club_tier'].nunique()),
             ' / '.join('%d (%.3f)' % (int(vc.get(t, 0)), vc.get(t, 0) / tot)
                        for t in [1, 2, 3, 4])))
        CT.append(dict(version=ver, pos=pos, coverage=cov(d, 'club_tier'), n=tot,
                       **{'t%d' % t: int(vc.get(t, 0)) for t in [1, 2, 3, 4]}))
pd.DataFrame(CT).to_csv(os.path.join(EV, 'g01_club_tier.csv'), index=False, encoding='utf-8-sig')

O()
O('   DOES CLUB TIER CARRY ANYTHING LEAGUE TIER DOES NOT?')
O('   Part I found League Tier is effectively BINARY in this objective (values 1-2 only). If the')
O('   two were redundant, Club Tier would add nothing; if League Tier is nearly constant, Club Tier')
O('   may be the only competitive-context variable with usable spread.')
O()
O('   %-16s %-5s %10s %10s %12s %12s   %s'
  % ('version', 'pos', 'tier vals', 'tier sd', 'rho(t,ct)', 'ct sd', 'interpretation'))
O('-' * 104)
CTT = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        mt, mc = valid(d, 'tier'), valid(d, 'club_tier')
        both = mt & mc
        r = spearman(d.loc[both, 'tier'], d.loc[both, 'club_tier'])
        tv = sorted(d.loc[mt, 'tier'].dropna().unique().tolist())
        sdt = float(d.loc[mt, 'tier'].std())
        sdc = float(d.loc[mc, 'club_tier'].std())
        note = 'club_tier has the spread' if sdc > sdt * 1.3 else 'comparable spread'
        O('   %-16s %-5s %10s %10.4f %12s %12.4f   %s'
          % (ver.replace('classification_', 'V'), pos,
             ','.join('%g' % v for v in tv), sdt, fmt(r), sdc, note))
        CTT.append(dict(version=ver, pos=pos, tier_values=len(tv), tier_sd=sdt,
                        club_tier_sd=sdc, rho_tier_clubtier=r))
pd.DataFrame(CTT).to_csv(os.path.join(EV, 'g01_tier_vs_clubtier.csv'), index=False,
                         encoding='utf-8-sig')

O()
O('   CLUB TIER AGAINST THE THREE CONTRASTS (bootstrap 95% interval, 2,000 resamples):')
O('   %-16s %-5s %-10s %22s %9s   %s'
  % ('version', 'pos', 'contrast', 'delta [95% CI]', 'n_a/n_b', 'beats the power floor?'))
O('-' * 104)
CD = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        m = valid(d, 'club_tier')
        for a, b in CONTRASTS:
            x = d.loc[m & (d.final_class == b), 'club_tier'].astype(float)
            z = d.loc[m & (d.final_class == a), 'club_tier'].astype(float)
            pt, lo, hi, na, nb = boot_delta(x, z)
            flo = min_detectable_delta(na, nb)
            ok = (not np.isnan(pt)) and abs(pt) >= flo and (lo > 0 or hi < 0)
            O('   %-16s %-5s %-10s %10s [%6s,%6s] %9s   %s'
              % (ver.replace('classification_', 'V'), pos, '%s|%s' % (a[:3], b[:3]),
                 fmt(pt, 3), fmt(lo, 3), fmt(hi, 3), '%d/%d' % (na, nb),
                 'YES' if ok else 'no'))
            CD.append(dict(version=ver, pos=pos, contrast='%s|%s' % (a[:3], b[:3]),
                           delta=pt, lo=lo, hi=hi, n_a=na, n_b=nb, floor=flo, significant=ok))
CDF = pd.DataFrame(CD)
CDF.to_csv(os.path.join(EV, 'g01_club_tier_contrasts.csv'), index=False, encoding='utf-8-sig')
O()
O('   Club Tier is signed so that HIGHER tier = WEAKER club (1 = strongest). A NEGATIVE delta for')
O('   the stronger class therefore means better players sit at stronger clubs, which is the')
O('   expected direction and a sanity check on the resource rather than a discovery.')
O('   significant contrasts: %d of %d' % (int(CDF.significant.sum()), len(CDF)))

# ---------------------------------------------------------------- 1.5 budget
O.head('1.5 THE MULTIPLE-COMPARISON BUDGET, DECLARED BEFORE TESTING')
nm = sum(len(metrics(v, p)) for v in VER for p in POS)
O('   candidate metric-cells (metric x version x position) : %s' % format(nm, ',d'))
O('   x 3 class contrasts                                  : %s' % format(nm * 3, ',d'))
O()
O('   At alpha = 0.05 an unadjusted scan of %s tests yields about %d false positives by'
  % (format(nm * 3, ',d'), int(0.05 * nm * 3)))
O('   construction. Benjamini-Hochberg FDR is therefore applied WITHIN each (version, position,')
O('   contrast) family in g03, and the report quotes q-values, not p-values.')
O()
O('   Three further guards used throughout:')
O('     * every effect size carries a bootstrap interval; a point estimate alone is never quoted')
O('     * the power floor of 1.2 is applied before interpretation')
O('     * block-level conclusions are preferred to single-metric ones, because a block has fewer')
O('       ways to be lucky than 71 individual metrics')

O.head('WHAT G01 ESTABLISHES')
O('   1. The Elite|Superstar contrast is real but weakly powered; it is treated as hypothesis-')
O('      generating, and no single-cell result there is reported as a finding.')
O('   2. Version A and Version B share their players, so version agreement is consistency under a')
O('      label-rule change, NOT replication. Position is the replication axis.')
O('   3. Club Tier is near-complete in these cells and has materially more spread than League Tier,')
O('      which is binary here -- so it is the competitive-context variable worth investigating.')
O('   4. The testing budget is declared and FDR-controlled from the start.')
O.save()
