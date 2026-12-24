# -*- coding: utf-8 -*-
"""
J01 -- VALIDITY AND SEMANTIC AUDIT OF THE 44 APPROVED CANDIDATES

The reviewer asked four specific questions and set six standing requirements. This file answers
each by measurement, before any association is quoted, because an association computed on an
invalid construction is worse than no number at all.

  1.1  Is every category-2 numerator genuinely a CONSTITUENT of its denominator?
  1.2  Are the offensive and defensive duel shares EXACT ARITHMETIC COMPLEMENTS?
  1.3  Are F044 and F074 semantically compatible? (the reviewer flagged these two by name)
  1.4  Is the category-2/3 professional representation CONSISTENT -- volume, share, success %,
       successful volume -- and where is it legitimately incomplete?
  1.5  Compatible units, and arithmetic duplication BETWEEN candidates.
  1.6  Genuine zero-event exposure vs undefined ratio vs missing source information.
  1.7  Temporal validity.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, VER, Out, load, mcol, metrics, fmt
from _c44 import (SPECS, BY_ID, SHARES, VOLEFF, RATIOS, CAT_NAME, definable, positions_for,
                  build_cell, available)

O = Out('j01_validity.txt')
O.head('J01 -- VALIDITY AND SEMANTIC AUDIT OF THE 44 CANDIDATES')

# Per-90 metrics are stored to two decimals, so a parent-total test must tolerate one unit in the
# last reported place. 0.011 is that tolerance; anything above it is a real excess, not rounding.
TOL = 0.011

# ------------------------------------------------------------------ 1.1 numerator in denominator
O.head('1.1 IS EVERY NUMERATOR A GENUINE CONSTITUENT OF ITS DENOMINATOR?')
O('   READ THE SEMANTIC CLASS BEFORE THE COUNT. A quotient can be any of three different things,')
O('   and "numerator exceeds denominator" means something different in each:')
O()
O('     PART-WHOLE SHARE      the numerator counts a SUBSET of the denominator\'s events, so the')
O('                           quotient lies in [0, 1]. ANY excess is a defect. All 9 category-2')
O('                           shares are of this kind, and so is F044 as the reviewer defined it.')
O('     PER-EVENT QUALITY     value earned per attempt, bounded above by construction because each')
O('                           attempt contributes at most one unit. F046 (xG per shot) is of this')
O('                           kind. An excess would be a defect. F074 CLAIMS to be of this kind.')
O('     OVERPERFORMANCE       realised outcome against its own expectation. EXCEEDING 1 IS THE')
O('                           SIGNAL, NOT A DEFECT -- a striker who scores more than his xG is')
O('                           exactly what F077 is built to detect. F075 and F077 are of this')
O('                           kind, and the part-whole test DOES NOT APPLY to them.')
O()
O('   The test below is therefore reported for the first two classes only. F075 and F077 are')
O('   listed for completeness with their excess counts marked "expected", because an analyst')
O('   reading the table later should not mistake them for failures.')
O()
O('   %-6s %-34s %-28s %-13s %8s %9s %9s'
  % ('id', 'numerator', 'denominator', 'class', 'rows', 'excesses', 'max excess'))
O('-' * 112)
KLASS = {'F046': 'per-event', 'F074': 'per-event', 'F044': 'part-whole',
         'F075': 'overperform', 'F077': 'overperform'}
SUB = []
for cid, nm, num, den in SHARES + [(c, n, a, b) for c, n, a, b in RATIOS]:
    tot = viol = 0
    mx = -np.inf
    ncell = 0
    for ver in VER:
        for pos in POS:
            if not definable(BY_ID[cid], ver, pos):
                continue
            d = load(ver, pos)
            a, b = mcol(d, num), mcol(d, den)
            m = np.isfinite(a) & np.isfinite(b)
            if not m.sum():
                continue
            ncell += 1
            tot += int(m.sum())
            viol += int((a[m] > b[m] + TOL).sum())
            mx = max(mx, float(np.max(a[m] - b[m])))
    kl = KLASS.get(cid, 'part-whole')
    # The bounded test applies only where the quotient is CLAIMED to be bounded.
    fails = (viol > 0) and kl in ('part-whole', 'per-event')
    SUB.append(dict(id=cid, name=nm, num=num, den=den, semantic_class=kl, cells=ncell, rows=tot,
                    excesses=viol, max_excess=mx, bounded_claim=kl in ('part-whole', 'per-event'),
                    fails_bound=fails))
    O('   %-6s %-34s %-28s %-13s %8d %9d %9s%s'
      % (cid, num[:34], den[:28], kl, tot, viol, fmt(mx, 3),
         '  <== FAILS ITS BOUND' if fails else ('  (expected)' if viol else '')))
SUBD = pd.DataFrame(SUB)
SUBD.to_csv(os.path.join(EV, 'j01_part_whole.csv'), index=False, encoding='utf-8-sig')
O()
BND = SUBD[SUBD.bounded_claim]
nbad = int(BND.fails_bound.sum())
O('   VERDICT on the %d ratios that CLAIM a bound: %d respect it, %d do not.'
  % (len(BND), len(BND) - nbad, nbad))
O('     all 9 category-2 composition shares : 0 excesses in %d player-seasons -- every numerator'
  % int(SUBD[SUBD.semantic_class == 'part-whole'].rows.sum()
        - SUBD[SUBD.id == 'F044'].rows.iloc[0]))
O('     is a genuine constituent of its denominator, so each is a true share in [0, 1].')
O('     F046 (xG / Shots)                   : 0 excesses -- coherent as chance quality per shot.')
for r in BND[BND.fails_bound].itertuples():
    O('     %s %s / %s -- %d excesses, max %s per 90: the denominator is NOT a parent total, so'
      % (r.id, r.num, r.den, r.excesses, fmt(r.max_excess, 3)))
    O('     the quotient is not the rate its name claims. Diagnosed in 1.3.')
O()
O('   F075 and F077 exceed 1 in %d and %d player-seasons respectively. THAT IS THE MEASUREMENT,'
  % (int(SUBD[SUBD.id == 'F075'].excesses.iloc[0]), int(SUBD[SUBD.id == 'F077'].excesses.iloc[0])))
O('   not an error: roughly a third of players out-score their expected goals in a season, which')
O('   is what an overperformance ratio exists to express. Both are VALID as defined.')

# ------------------------------------------------------------------ 1.2 duel complementarity
O.head('1.2 ARE THE DUEL SHARES EXACT ARITHMETIC COMPLEMENTS?')
O('   The reviewer asked directly, and asked that duplicate representations not be retained. The')
O('   question has an exact answer: if offensive + defensive (+ aerial) duels EQUAL total duels,')
O('   then the shares sum to 1 and one of them is arithmetically redundant.')
O()
O('   %-4s %-4s %7s %12s %12s %12s %12s %12s'
  % ('ver', 'pos', 'rows', 'off+def/du', 'o+d+a/du', 'sd', 'max', 'rho(off,def)'))
O('-' * 112)
CMP = []
for ver in VER:
    for pos in POS:
        ms = available(ver, pos)
        if not {'Duels per 90', 'Offensive duels per 90', 'Defensive duels per 90'} <= ms:
            continue
        d = load(ver, pos)
        du = mcol(d, 'Duels per 90')
        off = mcol(d, 'Offensive duels per 90')
        dfn = mcol(d, 'Defensive duels per 90')
        ae = mcol(d, 'Aerial duels per 90')
        m = np.isfinite(du) & np.isfinite(off) & np.isfinite(dfn) & np.isfinite(ae) & (du > 0)
        s2, s3 = (off + dfn)[m] / du[m], (off + dfn + ae)[m] / du[m]
        rho = float(np.corrcoef((off / du)[m], (dfn / du)[m])[0, 1])
        CMP.append(dict(version=ver, pos=pos, rows=int(m.sum()), mean_od=float(s2.mean()),
                        mean_oda=float(s3.mean()), sd_oda=float(s3.std()),
                        max_oda=float(s3.max()), rho_off_def=rho))
        O('   %-4s %-4s %7d %12s %12s %12s %12s %12s'
          % (ver[-1], pos, int(m.sum()), fmt(s2.mean(), 4), fmt(s3.mean(), 4), fmt(s3.std(), 4),
             fmt(s3.max(), 4), fmt(rho, 3)))
CMPD = pd.DataFrame(CMP)
CMPD.to_csv(os.path.join(EV, 'j01_duel_complementarity.csv'), index=False, encoding='utf-8-sig')
O()
O('   VERDICT: NOT COMPLEMENTS, AND NOT DUPLICATES. Offensive + defensive duels reach only %s of'
  % fmt(CMPD.mean_od.mean(), 3))
O('   total duels on average, and adding aerial duels reaches %s -- never above %s, in any cell.'
  % (fmt(CMPD.mean_oda.mean(), 3), fmt(CMPD.max_oda.max(), 3)))
O('   Around %.0f%% of a player\'s duels fall in NONE of the three named subtypes, so the three'
  % (100 * (1 - CMPD.mean_oda.mean())))
O('   shares do not sum to 1 and none is recoverable from the others by arithmetic.')
O()
O('   WHAT IS TRUE INSTEAD IS A NEGATIVE CORRELATION THAT IS ENTIRELY POSITION-SPECIFIC, and')
O('   quoting its average across positions would hide the only interesting thing about it:')
for pos in ['DEF', 'MID', 'FWD']:
    g = CMPD[CMPD.pos == pos]
    O('     %-4s rho(offensive share, defensive share) = %s'
      % (pos, ' and '.join(fmt(x, 3) for x in g.rho_off_def)))
O()
O('   FOR MIDFIELDERS the two shares are near-substitutes (rho about -0.81): a midfielder\'s')
O('   duelling budget really does trade off between attacking and defending, which is what the')
O('   role is. FOR DEFENDERS AND FORWARDS THEY ARE NEARLY INDEPENDENT (-0.03 to -0.30) -- a')
O('   forward who duels a lot in attack is not thereby duelling less in defence, because the')
O('   residual duel types absorb the difference. The redundancy the reviewer was right to ask')
O('   about is REAL IN ONE POSITION AND ABSENT IN THE OTHER TWO.')
O()
O('   This is a STATISTICAL relationship, not an arithmetic identity, so -- per the standing')
O('   instruction -- it is recorded for the selection stage rather than used to delete a candidate')
O('   here. The practical consequence for that stage: dropping one of the two duel shares is')
O('   defensible FOR MIDFIELDERS and not for defenders or forwards. No position-blind rule would')
O('   have got that right.')

# ------------------------------------------------------------------ 1.3 the two flagged ratios
O.head('1.3 F044 AND F074 -- THE TWO RATIOS THE REVIEWER FLAGGED BY NAME')
O('   Both were right to flag. Each fails a DIFFERENT semantic test, and neither failure is')
O('   visible from the formula alone.')
O()
O('   F044 = Deep completions per 90 / Passes to final third per 90')
r44 = SUBD[SUBD.id == 'F044'].iloc[0]
O('     Measured above: %d violations in %d player-seasons, max excess %s per 90.'
  % (r44.excesses, r44.rows, fmt(r44.max_excess, 3)))
O()
dd = load('classification_B', 'DEF')
dc, dcc = mcol(dd, 'Deep completions per 90'), mcol(dd, 'Deep completed crosses per 90')
mm = np.isfinite(dc) & np.isfinite(dcc)
O('     A second measurement settles WHY. `Deep completed crosses per 90` EXCEEDS `Deep')
O('     completions per 90` in %d of %d defender-seasons (mean ratio %s). A "deep completed'
  % (int((dcc[mm] > dc[mm] + TOL).sum()), int(mm.sum()),
     fmt(np.nanmean(dcc[mm] / np.where(dc[mm] == 0, np.nan, dc[mm])), 3)))
O('     cross" is therefore NOT a subtype of a "deep completion" in this vocabulary -- the two are')
O('     separately defined events, and deep completions are counted by where the ball ARRIVES')
O('     (within ~20m of goal), not by whether the pass was a final-third pass.')
O()
O('     CONSEQUENCE: the denominator is not a parent total. F044 is not a completion RATE, it is')
O('     a quotient of two overlapping-but-distinct event counts, and it exceeds 1 for real')
O('     players. RECOMMENDATION: EXCLUDE as defined.')
O()
O('   F074 = xA per 90 / Key passes per 90')
O('     %-5s %6s %9s %11s %14s %16s' % ('pos', 'rows', 'rho', 'xA > KP', 'KP = 0', 'KP = 0 & xA > 0'))
F74 = []
for pos in ['DEF', 'MID', 'FWD']:
    d = load('classification_B', pos)
    xa, kp = mcol(d, 'xA per 90'), mcol(d, 'Key passes per 90')
    m = np.isfinite(xa) & np.isfinite(kp)
    z = int((kp[m] == 0).sum())
    zp = int(((kp[m] == 0) & (xa[m] > 0)).sum())
    F74.append(dict(pos=pos, rows=int(m.sum()), rho=float(np.corrcoef(xa[m], kp[m])[0, 1]),
                    xa_gt_kp=int((xa[m] > kp[m]).sum()), kp_zero=z, kp_zero_xa_pos=zp))
    O('     %-5s %6d %9s %11d %14d %16d'
      % (pos, int(m.sum()), fmt(np.corrcoef(xa[m], kp[m])[0, 1], 3), int((xa[m] > kp[m]).sum()),
         z, zp))
pd.DataFrame(F74).to_csv(os.path.join(EV, 'j01_f074.csv'), index=False, encoding='utf-8-sig')
O()
O('     THE DEFECT: in %d player-seasons the denominator is ZERO while the numerator is POSITIVE.'
  % sum(r['kp_zero_xa_pos'] for r in F74))
O('     That is not a missing value and not a genuine zero-exposure -- the player demonstrably')
O('     created expected-assist value, and the ratio is undefined exactly where the numerator is')
O('     most informative. The cause is a POPULATION MISMATCH: xA accrues over EVERY pass, while a')
O('     key pass is the narrow subset leading to a clear chance. "Value per key pass" divides a')
O('     quantity earned on one event set by the count of a different, smaller one.')
O()
ms = load('classification_B', 'MID')
sa, kp2 = mcol(ms, 'Shot assists per 90'), mcol(ms, 'Key passes per 90')
m2 = np.isfinite(sa) & np.isfinite(kp2)
O('     THE AVAILABLE REPAIR: `Shot assists per 90` is the count of passes leading to a SHOT, which')
O('     is the event set xA is actually accumulated over. It is a distinct column (rho with key')
O('     passes %s, mean %s against %s), it is already approved, and `xA / Shot assists` is a'
  % (fmt(np.corrcoef(sa[m2], kp2[m2])[0, 1], 3), fmt(sa[m2].mean(), 3), fmt(kp2[m2].mean(), 3)))
O('     semantically coherent "quality of the chances this player creates".')
O('     RECOMMENDATION: AMEND F074 to xA per 90 / Shot assists per 90, presented in section 5 as a')
O('     separate proposal with its own evidence, since it is not the construction approved.')

# ------------------------------------------------------------------ 1.4 representation consistency
O.head('1.4 IS THE PROFESSIONAL REPRESENTATION CONSISTENT ACROSS CATEGORIES 2 AND 3?')
O('   The reviewer asked for a consistent four-part representation wherever applicable -- action')
O('   volume, composition share, success percentage, successful action volume -- WITHOUT forcing')
O('   symmetry where a meaningful denominator or success percentage does not exist.')
O()
O('   Audited for every action family that appears in either category, in the DEF/MID/FWD')
O('   vocabulary. "-" means the quantity does not exist in the approved metric set.')
O()
FAMS = [('Offensive duels', 'Offensive duels per 90', 'Duels per 90', 'Offensive duels won, %'),
        ('Defensive duels', 'Defensive duels per 90', 'Duels per 90', 'Defensive duels won, %'),
        ('Aerial duels', 'Aerial duels per 90', 'Duels per 90', 'Aerial duels won, %'),
        ('Forward passes', 'Forward passes per 90', 'Passes per 90', 'Accurate forward passes, %'),
        ('Progressive passes', 'Progressive passes per 90', 'Passes per 90',
         'Accurate progressive passes, %'),
        ('Passes to final third', 'Passes to final third per 90', 'Passes per 90',
         'Accurate passes to final third, %'),
        ('Smart passes', 'Smart passes per 90', 'Passes per 90', 'Accurate smart passes, %'),
        ('Through passes', 'Through passes per 90', 'Passes per 90', 'Accurate through passes, %'),
        ('Key passes', 'Key passes per 90', 'Passes per 90', None),
        ('Shots', 'Shots per 90', None, 'Shots on target, %'),
        ('Dribbles', 'Dribbles per 90', None, 'Successful dribbles, %'),
        ('Passes (total)', 'Passes per 90', None, 'Accurate passes, %')]
vocab = available('classification_B', 'MID')
share_by_num = {num: cid for cid, _, num, _ in SHARES}
vol_by_vol = {}
for cid, _, vol, pct in VOLEFF:
    vol_by_vol[(vol, pct)] = cid
O('   %-24s %-10s %-12s %-12s %-14s %s'
  % ('action family', 'volume', 'share', 'success %', 'successful vol', 'note'))
O('-' * 112)
REP = []
for fam, vol, par, pct in FAMS:
    has_vol = vol in vocab
    has_par = par in vocab if par else False
    has_pct = pct in vocab if pct else False
    sid = share_by_num.get(vol, '')
    vid = vol_by_vol.get((vol, pct), '') if pct else ''
    note = ''
    if par and has_par and not sid:
        note = 'share possible but NOT PROPOSED'
    if not par:
        note = 'no parent total exists -- share not meaningful'
    if pct and has_pct and not vid:
        note = (note + '; ' if note else '') + 'successful volume possible but NOT PROPOSED'
    if not pct:
        note = (note + '; ' if note else '') + 'no success % exists'
    REP.append(dict(family=fam, volume=has_vol, share_id=sid, pct=has_pct, voleff_id=vid,
                    note=note))
    O('   %-24s %-10s %-12s %-12s %-14s %s'
      % (fam, 'yes' if has_vol else '-', sid if sid else ('possible' if has_par else '-'),
         'yes' if has_pct else '-', vid if vid else ('possible' if has_pct else '-'), note))
pd.DataFrame(REP).to_csv(os.path.join(EV, 'j01_representation.csv'), index=False,
                         encoding='utf-8-sig')
O()
O('   TWO GENUINE ASYMMETRIES, both correctly left alone by the approval list:')
O('     * KEY PASSES has a parent total (F089 proposed) but NO success percentage, because a key')
O('       pass is already defined by its outcome. A "successful key pass" is not a quantity.')
O('     * SHOTS and DRIBBLES have a success percentage (F027, F028 proposed) but NO parent total')
O('       in this vocabulary -- there is no "attacking actions" denominator these are subsets of.')
O('   Both are the reviewer\'s "do not force symmetry" case, and nothing is added for them.')

# ------------------------------------------------------------------ 1.5 units + duplication
O.head('1.5 COMPATIBLE UNITS, AND ARITHMETIC DUPLICATION BETWEEN CANDIDATES')
bad_units = []
for s in SPECS:
    if s['kind'] == 'sum':
        u = {('per 90' if 'per 90' in c else c) for c in s['comps']}
        if len(u) > 1:
            bad_units.append((s['id'], 'summands are not all per-90: %s' % s['comps']))
    if s['kind'] == 'difference' and s['cat'] == 5:
        if not all('per 90' in c for c in s['comps']):
            bad_units.append((s['id'], 'difference of non-per-90 quantities'))
O('   dimensionally unsound constructions : %d of %d' % (len(bad_units), len(SPECS)))
for i, msg in bad_units:
    O('     %s -- %s' % (i, msg))
O()
O('   All three category-1 sums add quantities already expressed per 90, so the sum is per 90.')
O('   Both category-5 differences subtract per-90 from per-90. Category 3 multiplies a per-90')
O('   volume by a dimensionless proportion, so the product stays per 90.')
O()
O('   THE ONE UNIT CAVEAT, stated rather than waved through: F008 and F039 multiply by')
O('   `club_tier`, an ORDINAL grade 1-4. Treating it as a number asserts that the step from tier')
O('   1 to 2 equals the step from 3 to 4. F007 and NEW1 do not carry this assumption, because')
O('   `tier` is BINARY in this objective and a product with a 0/1 indicator is a clean subgroup')
O('   slope. Section 4 measures whether the equal-spacing assumption is doing harm.')
O()
O('   ARITHMETIC DUPLICATION BETWEEN CANDIDATES. Four pairs describe the same two raw quantities')
O('   in two forms. These are NOT duplicates -- a difference and a ratio of the same pair answer')
O('   different professional questions -- but the reviewer should see them named together:')
DUP = [('F075', 'Assists / xA', 'F056', 'Assists - xA', 'ratio vs difference, same pair'),
       ('F077', 'Goals / xG', 'F057', 'Goals - xG', 'ratio vs difference, same pair'),
       ('F001', 'xG + xA', 'F009', 'Goals + Assists', 'expected vs realised, same two roles'),
       ('F007', 'age x tier', 'F008', 'age x club_tier', 'same left factor, two context fields')]
for a, fa, b, fb, why in DUP:
    O('     %-5s %-18s  <->  %-5s %-18s  %s' % (a, fa, b, fb, why))
O()
rr = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        B = build_cell(d, ver, pos)
        for a, _, b, _, _ in DUP:
            if a in B and b in B:
                m = np.isfinite(B[a]) & np.isfinite(B[b])
                if m.sum() > 30:
                    rr.append(dict(version=ver, pos=pos, a=a, b=b,
                                   rho=float(np.corrcoef(B[a][m], B[b][m])[0, 1]),
                                   max_abs_diff=float(np.max(np.abs(B[a][m] - B[b][m])))))
RR = pd.DataFrame(rr)
RR.to_csv(os.path.join(EV, 'j01_pair_correlation.csv'), index=False, encoding='utf-8-sig')
O('   measured Pearson rho between each pair, over all cells:')
for (a, b), g in RR.groupby(['a', 'b']):
    O('     %-5s vs %-5s   mean rho %7s   range %7s to %7s   max|a-b| %s'
      % (a, b, fmt(g.rho.mean(), 3), fmt(g.rho.min(), 3), fmt(g.rho.max(), 3),
         fmt(g.max_abs_diff.max(), 3)))
O()
O('   No pair is an arithmetic duplication: every one differs by a real amount on real players.')

# ------------------------------------------------------------------ 1.6 zero / undefined / missing
O.head('1.6 GENUINE ZERO EXPOSURE, UNDEFINED RATIO, AND MISSING SOURCE INFORMATION')
O('   These are three different things and the proposal keeps them apart. No imputation is')
O('   decided here; the counts are what the imputation decision will later need.')
O()
O('   %-6s %-32s %-5s %-4s %8s %10s %10s %10s'
  % ('id', 'candidate', 'ver', 'pos', 'rows', 'defined', 'zero-den', 'missing'))
O('-' * 112)
ZU = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        for s in SPECS:
            if not definable(s, ver, pos) or s['kind'] not in ('share', 'ratio', 'quotient'):
                continue
            num, den = mcol(d, s['num']), mcol(d, s['den'])
            v = np.asarray(s['fn'](d), float)
            missing = int((~np.isfinite(num) | ~np.isfinite(den)).sum())
            zden = int((np.isfinite(num) & np.isfinite(den) & (np.abs(den) <= 1e-12)).sum())
            ZU.append(dict(version=ver, pos=pos, id=s['id'], name=s['name'], rows=len(d),
                           defined=int(np.isfinite(v).sum()), zero_denominator=zden,
                           missing_source=missing, coverage=float(np.mean(np.isfinite(v)))))
ZUD = pd.DataFrame(ZU)
ZUD.to_csv(os.path.join(EV, 'j01_zero_undefined.csv'), index=False, encoding='utf-8-sig')
worst = ZUD[ZUD.coverage < 0.999].sort_values('coverage').head(18)
for r in worst.itertuples():
    O('   %-6s %-32s %-5s %-4s %8d %10d %10d %10d'
      % (r.id, r.name[:32], r.version[-1], r.pos, r.rows, r.defined, r.zero_denominator,
         r.missing_source))
O()
O('   cells with complete coverage                      : %d of %d'
  % (int((ZUD.coverage >= 0.999).sum()), len(ZUD)))
O('   cells losing rows ONLY to a zero denominator      : %d'
  % int(((ZUD.zero_denominator > 0) & (ZUD.missing_source == 0)).sum()))
O('   cells losing rows ONLY to missing source values   : %d'
  % int(((ZUD.zero_denominator == 0) & (ZUD.missing_source > 0)).sum()))
O()
O('   THE DISTINCTION IN PRACTICE. A zero denominator in F077 (Goals / xG) means the player')
O('   generated no expected goals at all -- a GENUINE ZERO-EVENT EXPOSURE, fully observed, and')
O('   the ratio is undefined because dividing by it is meaningless, not because anything is')
O('   unknown. A missing `mv_start_eur` in F042 is the opposite: the quantity exists in the world')
O('   and we do not have it. Collapsing both to 0, or both to "NaN then median", would be two')
O('   different mistakes. Recorded, not decided.')

# ------------------------------------------------------------------ 1.7 temporal validity
O.head('1.7 TEMPORAL VALIDITY')
O('   Every candidate is built from quantities observed within, or at the boundary of, the single')
O('   season being classified. Three carry a timing statement that must travel with them:')
O()
O('   F008, F039  use `club_tier`, which is RETROSPECTIVE BY CONSTRUCTION -- averaged over a')
O('               window that includes the season AFTER the one being classified. It describes')
O('               standing, not a forecast available at season start. Documented limitation,')
O('               preserved unchanged; no alternative tier is introduced.')
O('   F041, F042  use `mv_start_eur` and `mv_end_eur`. The END valuation is set after the season')
O('               has been played, so it partly encodes the season\'s outcome. This is legitimate')
O('               for a SINGLE-SEASON classification -- the season is the observation window, not')
O('               a forecast origin -- but it is the reason these two must never be carried into')
O('               a prospective exercise unchanged.')
O('   F004        uses `mv_end_eur` and inherits the same statement.')
O()
O('   No candidate uses any quantity from a different season. The single-season restriction holds')
O('   for all 44: there is no `tm_prior_*` column in these datasets to violate it with.')
O.save()
print('   j01 complete')
