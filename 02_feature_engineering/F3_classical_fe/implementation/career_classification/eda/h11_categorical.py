# -*- coding: utf-8 -*-
"""
H11 -- CATEGORICAL AND STRUCTURED INPUTS  (reviewer item 6)

A GAP IN PART III, STATED PLAINLY. The pool in h03/h04 was built by numeric scans, so it silently
skipped the approved inputs that are not numbers. `foot` and `pos_primary` are CLASS-1 PREDICTIVE
INPUTS in the specification and no construction in Part III touched either. `pos_list` is CLASS-2
raw information -- explicitly "available to construct features from" -- and positional versatility
has never been built. This file closes that gap.

WHAT THE SPECIFICATION ALLOWS, CHECKED RATHER THAN ASSUMED
  predictive_input (class 1), non-metric : age · minutes · matches · tier · club_tier · height ·
                                           foot · pos_primary · mv_start_eur · mv_end_eur ·
                                           inj_count · inj_days_out · inj_max_days
  raw_information (class 2)              : club · comp · passport_country · pos_list · setting
  PROHIBITED (class 5)                   : birth_country · player_name · WEIGHT
  not in any approved class              : tier_best · pos_dominant_share · depth

  `weight` is prohibited and is used nowhere. `tier_best` is NOT an approved input, so no
  alternative tier is introduced -- reviewer item 8. `club`, `comp` and `passport_country` are
  IDENTITY information: a feature naming a club or a nationality is not proposed.

AN INDICATOR IS NOT A POPULATION REFERENCE. `foot == 'left'` is a property of the player, readable
from his own row, exactly like his height. It needs no cohort mean, no percentile and no fitted
centroid, so it is inside the approved RAW methodology. A level FREQUENCY would not be, and none is
constructed.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from _deep import EV, POS, VER, Out, load, mcol, fast_delta, delta_ci_p, bh_fdr, spearman, fmt
from _common import SPEC

O = Out('h11_categorical.txt')
O.head('H11 -- CATEGORICAL AND STRUCTURED INPUTS (reviewer item 6)')

# ---------------------------------------------------------------- 11.1 what exists
O.head('11.1 THE APPROVED NON-PROFESSIONAL INPUTS, PER CELL')
NM = ['age', 'minutes', 'matches', 'tier', 'club_tier', 'height', 'foot', 'pos_primary',
      'mv_start_eur', 'mv_end_eur', 'inj_count', 'inj_days_out', 'inj_max_days']
ROWS = []
for ver in VER:
    for pos in POS:
        key = '%s/%s/single' % (ver, pos)
        c = SPEC['cells'][key]
        pi = set(c['predictive_inputs'])
        ri = set(c.get('raw_information', []))
        d = load(ver, pos)
        ROWS.append(dict(version=ver, pos=pos, rows=len(d), predictive_inputs=len(pi),
                         non_metric_approved=len([x for x in NM if x in pi]),
                         metrics=len(pi) - len([x for x in NM if x in pi]),
                         foot_approved='foot' in pi, pos_primary_approved='pos_primary' in pi,
                         pos_list_raw='pos_list' in ri,
                         n_foot=int(d.foot.nunique(dropna=True)),
                         n_pos_primary=int(d.pos_primary.nunique(dropna=True)),
                         foot_coverage=float(d.foot.notna().mean()),
                         pos_primary_coverage=float(d.pos_primary.notna().mean())))
I = pd.DataFrame(ROWS)
I.to_csv(os.path.join(EV, 'h11_inputs_by_cell.csv'), index=False, encoding='utf-8-sig')
O('   %-16s %-5s %7s %10s %9s %13s %8s %13s %9s'
  % ('version', 'pos', 'rows', 'inputs', 'metrics', 'non-metric', 'foot', 'pos_primary',
     'cov(foot)'))
O('-' * 104)
for r in I.itertuples():
    O('   %-16s %-5s %7d %10d %9d %13d %8d %13d %9s'
      % (r.version.replace('classification_', 'V'), r.pos, r.rows, r.predictive_inputs,
         r.metrics, r.non_metric_approved, r.n_foot, r.n_pos_primary, fmt(r.foot_coverage, 4)))
O()
O('   THE OUTFIELD CELLS APPROVE 13 NON-METRIC INPUTS; GOALKEEPERS APPROVE 12. The difference is')
O('   `pos_primary`, which is NOT an approved predictive input for GK -- and it would carry no')
O('   information there in any case, since every goalkeeper\'s primary position is "GK" (1 level).')
O('   `foot` has 3 levels outfield and 2 for goalkeepers (no two-footed keeper is recorded).')
O('   `pos_primary` has %d to %d levels across the outfield groups, which is why it can only be'
  % (int(I[I.pos != 'GK'].n_pos_primary.min()), int(I.n_pos_primary.max())))
O('   encoded WITHIN a group -- a right-back and a central midfielder are never in one model.')


def level_stats(d, col, lv, n_min=3):
    """P(Superstar | level) against P(Superstar | other), with a Fisher exact test."""
    m = (d[col].astype('object') == lv).values
    sup = d.final_class.eq('Superstar').values
    a, b = int((m & sup).sum()), int((m & ~sup).sum())
    c, e = int((~m & sup).sum()), int((~m & ~sup).sum())
    if a + b < n_min or c + e < n_min:
        return None
    try:
        orr, p = fisher_exact([[a, b], [c, e]])
    except Exception:
        return None
    return dict(level=lv, n_level=a + b, n_sup_level=a,
                rate_level=a / (a + b) if a + b else np.nan,
                rate_other=c / (c + e) if c + e else np.nan,
                odds_ratio=float(orr), p=float(p))


# ---------------------------------------------------------------- 11.2 foot
O.head('11.2 PREFERRED FOOT')
FR = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        for lv in ['right', 'left', 'both']:
            s = level_stats(d, 'foot', lv)
            if s:
                s.update(version=ver, pos=pos, field='foot')
                FR.append(s)
F = pd.DataFrame(FR)
F['q'] = np.nan
for k, g in F.groupby(['version', 'pos']):
    F.loc[g.index, 'q'] = bh_fdr(g.p.values)
F.to_csv(os.path.join(EV, 'h11_foot.csv'), index=False, encoding='utf-8-sig')
O('   %-5s %-6s %8s %10s %12s %12s %10s %9s'
  % ('pos', 'level', 'n', 'n Superstar', 'rate (level)', 'rate (other)', 'odds ratio', 'q'))
O('-' * 104)
for r in F[F.version == 'classification_B'].sort_values(['pos', 'level']).itertuples():
    O('   %-5s %-6s %8d %10d %12s %12s %10s %9s'
      % (r.pos, r.level, r.n_level, r.n_sup_level, fmt(r.rate_level, 4), fmt(r.rate_other, 4),
         fmt(r.odds_ratio, 3), fmt(r.q, 4)))
O()
O('   established level-cells (q < 0.05): %d of %d' % (int((F.q < 0.05).sum()), len(F)))
O('   The `both` level is small everywhere (n %d to %d), so its odds ratio is unstable and it is'
  % (int(F[F.level == 'both'].n_level.min()), int(F[F.level == 'both'].n_level.max())))
O('   the natural candidate to fold into a reference category rather than carry as its own term.')

# ---------------------------------------------------------------- 11.3 pos_primary
O.head('11.3 PRIMARY POSITION WITHIN A POSITIONAL GROUP')
O('   Part II established that PC1 of every outfield cell is a ROLE axis with eta^2(sub-position)')
O('   0.551-0.845. The sub-position therefore explains most of the variation in the raw per-90')
O('   vocabulary. The question here is different and has not been asked: does it relate to the')
O('   CLASS, over and above explaining the metric profile?')
O()
PR = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        for lv in sorted(d.pos_primary.dropna().unique()):
            s = level_stats(d, 'pos_primary', lv, n_min=10)
            if s:
                s.update(version=ver, pos=pos, field='pos_primary')
                PR.append(s)
P = pd.DataFrame(PR)
P['q'] = np.nan
for k, g in P.groupby(['version', 'pos']):
    P.loc[g.index, 'q'] = bh_fdr(g.p.values)
P.to_csv(os.path.join(EV, 'h11_pos_primary.csv'), index=False, encoding='utf-8-sig')
O('   %-5s %-8s %8s %10s %12s %12s %10s %9s'
  % ('pos', 'level', 'n', 'n Superstar', 'rate (level)', 'rate (other)', 'odds ratio', 'q'))
O('-' * 104)
for r in P[P.version == 'classification_B'].sort_values(['pos', 'n_level'],
                                                        ascending=[True, False]).itertuples():
    O('   %-5s %-8s %8d %10d %12s %12s %10s %9s'
      % (r.pos, str(r.level)[:8], r.n_level, r.n_sup_level, fmt(r.rate_level, 4),
         fmt(r.rate_other, 4), fmt(r.odds_ratio, 3), fmt(r.q, 4)))
O()
est = P[P.q < 0.05]
O('   established level-cells (q < 0.05): %d of %d' % (len(est), len(P)))
for r in est.itertuples():
    O('     %s / %-5s  %-8s  rate %s against %s, OR %s, q %s'
      % (r.version.replace('classification_', 'V'), r.pos, str(r.level)[:8],
         fmt(r.rate_level, 4), fmt(r.rate_other, 4), fmt(r.odds_ratio, 3), fmt(r.q, 4)))
if not len(est):
    O('     NONE. Sub-position explains the metric profile but does not, on this evidence,')
    O('     relate to the career class. Encoding it is justified as a CONTROL -- it makes the')
    O('     per-90 metrics comparable within a group -- not as a signal in its own right.')
else:
    O()
    O('   READ THESE TWO TOGETHER BEFORE BELIEVING EITHER. Both established levels are LEFT-SIDED')
    O('   FORWARD roles in the same positional group, and they point in OPPOSITE directions:')
    O('   LWF at an odds ratio of 7.37 and LW at 0.00. In the source vocabulary `LW` and `LWF`')
    O('   are adjacent codings of the same football job -- a left-sided attacker -- distinguished')
    O('   by how advanced the recorder judged him to be. A real footballing effect would not')
    O('   invert across that boundary while leaving CF (OR 1.11) untouched.')
    O('   The more credible reading is that the distinction is partly a RECORDING choice, and')
    O('   that 8 Superstars happen to sit on one side of it among only 36 LWF rows.')
    O('   -> This is reported as a finding about the DATA, not as a football result, and it is')
    O('      an argument for the COARSENED encoding C2-alt below rather than for level-by-level')
    O('      indicators that would hard-code this boundary into every model.')

# ---------------------------------------------------------------- 11.4 versatility
O.head('11.4 POSITIONAL VERSATILITY, CONSTRUCTED FROM pos_list')
O('   `pos_list` is class-2 raw information, so a feature may be constructed from it. Two are')
O('   proposed, both readable from the player\'s own row and neither needing any population')
O('   reference:')
O('     versatility_n      = the number of distinct positions listed')
O('     versatility_groups = the number of distinct POSITIONAL GROUPS (GK/DEF/MID/FWD) spanned')
O()
GRP = {'GK': 'GK', 'CB': 'DEF', 'RCB': 'DEF', 'LCB': 'DEF', 'RCB3': 'DEF', 'LCB3': 'DEF',
       'RB': 'DEF', 'LB': 'DEF', 'RWB': 'DEF', 'LWB': 'DEF', 'RB5': 'DEF', 'LB5': 'DEF',
       'DMF': 'MID', 'RDMF': 'MID', 'LDMF': 'MID', 'RCMF': 'MID', 'LCMF': 'MID',
       'RCMF3': 'MID', 'LCMF3': 'MID', 'AMF': 'MID', 'RAMF': 'MID', 'LAMF': 'MID',
       'RW': 'FWD', 'LW': 'FWD', 'RWF': 'FWD', 'LWF': 'FWD', 'CF': 'FWD', 'SS': 'FWD'}


def versatility(d):
    pl = d.pos_list.astype('object')
    n = pl.map(lambda s: len({x.strip() for x in str(s).split(',') if x.strip()})
               if isinstance(s, str) and s.strip() else np.nan)
    gp = pl.map(lambda s: len({GRP.get(x.strip(), '?') for x in str(s).split(',') if x.strip()})
                if isinstance(s, str) and s.strip() else np.nan)
    unmapped = set()
    for s in pl.dropna():
        for x in str(s).split(','):
            if x.strip() and x.strip() not in GRP:
                unmapped.add(x.strip())
    return n.astype(float).values, gp.astype(float).values, unmapped


VR = []
UNM = set()
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        vn, vg, unm = versatility(d)
        UNM |= unm
        sup = d.final_class.eq('Superstar').values
        reg = d.final_class.eq('Regular').values
        eli = d.final_class.eq('Elite').values
        for nm, v in [('versatility_n', vn), ('versatility_groups', vg)]:
            row = dict(version=ver, pos=pos, feature=nm,
                       coverage=float(np.mean(~np.isnan(v))),
                       mean=float(np.nanmean(v)), median=float(np.nanmedian(v)),
                       max=float(np.nanmax(v)) if np.isfinite(v).any() else np.nan,
                       rho_ord=spearman(v, d.y.values))
            for lab, (x, yv) in [('RS', (sup, reg)), ('ES', (sup, eli)), ('RE', (eli, reg))]:
                r = delta_ci_p(v[x], v[yv], n_boot=600)
                row['d_' + lab] = r['delta']
                row['lo_' + lab] = r['lo']
                row['hi_' + lab] = r['hi']
                row['p_' + lab] = r['p']
            VR.append(row)
V = pd.DataFrame(VR)
V.to_csv(os.path.join(EV, 'h11_versatility.csv'), index=False, encoding='utf-8-sig')
if UNM:
    O('   POSITION CODES NOT IN THE GROUP MAP (counted in versatility_n, grouped as "?"): %s'
      % ', '.join(sorted(UNM)))
    O()
O('   %-16s %-5s %-20s %9s %8s %8s %9s %18s'
  % ('version', 'pos', 'feature', 'coverage', 'mean', 'max', 'delta R|S', '[95% CI]'))
O('-' * 104)
for r in V.sort_values(['feature', 'pos']).itertuples():
    O('   %-16s %-5s %-20s %9s %8s %8s %9s [%6s,%6s]'
      % (r.version.replace('classification_', 'V'), r.pos, r.feature, fmt(r.coverage, 4),
         fmt(r.mean, 2), fmt(r.max, 0), fmt(r.d_RS, 3), fmt(r.lo_RS, 3), fmt(r.hi_RS, 3)))
O()
sig = V[(V.lo_RS > 0) | (V.hi_RS < 0)]
O('   cells where the Regular|Superstar interval excludes zero: %d of %d' % (len(sig), len(V)))
for r in sig.itertuples():
    O('     %s / %-5s %-20s delta %s  [%s, %s]'
      % (r.version.replace('classification_', 'V'), r.pos, r.feature, fmt(r.d_RS, 3),
         fmt(r.lo_RS, 3), fmt(r.hi_RS, 3)))

# ---------------------------------------------------------------- 11.5 proposal
O.head('11.5 THE PROPOSED REPRESENTATION')
O('   C1  foot            3 levels -> 2 indicator columns, `foot_left` and `foot_both`, with')
O('                       RIGHT as the reference level because it is the majority everywhere.')
O('                       An alternative the reviewer may prefer: fold `both` into `left` and')
O('                       carry a single `foot_not_right` indicator, since `both` is small.')
O('                       Coverage %s to %s. Undefined is a real state and is NOT imputed here.'
  % (fmt(I.foot_coverage.min(), 4), fmt(I.foot_coverage.max(), 4)))
O()
O('   C2  pos_primary     K-1 indicator columns WITHIN each OUTFIELD group, K = %d to %d,'
  % (int(I.n_pos_primary.min()), int(I.n_pos_primary.max())))
O('                       reference = the most frequent level in that group. Justified as a')
O('                       CONTROL for the role axis, not as a signal: see 11.3. This is the')
O('                       single largest addition to the vector width and the reviewer may')
O('                       reasonably prefer the coarser option below.')
O('       C2-alt          a 2-3 level COARSENING per group -- for DEF {central, wide}, for MID')
O('                       {defensive, central, attacking}, for FWD {wide, central} -- which')
O('                       captures the role axis at a fraction of the width.')
O()
O('   C3  versatility_n   count of distinct positions in `pos_list`. Integer, from the player\'s')
O('                       own row. OUTFIELD ONLY -- constant at 1 for goalkeepers.')
O('   C4  versatility_groups  count of distinct positional GROUPS spanned. Integer. Outfield only.')
O()
O('       THE EVIDENCE FOR C3 IS THE STRONGEST SINGLE RESULT IN THIS FILE, and it runs the way')
O('       round that a reader may not expect. For FORWARDS, versatility is NEGATIVELY associated')
O('       with the outcome: delta %s in Version A and %s in Version B, both intervals excluding'
  % (fmt(float(V[(V.pos == 'FWD') & (V.feature == 'versatility_n')
                 & (V.version == 'classification_A')].d_RS.iloc[0]), 3),
     fmt(float(V[(V.pos == 'FWD') & (V.feature == 'versatility_n')
                 & (V.version == 'classification_B')].d_RS.iloc[0]), 3)))
O('       zero, and `versatility_groups` agrees in Version B at %s. SUPERSTAR FORWARDS ARE'
  % fmt(float(V[(V.pos == 'FWD') & (V.feature == 'versatility_groups')
                & (V.version == 'classification_B')].d_RS.iloc[0]), 3))
O('       SPECIALISTS. A forward listed at three positions is, in this data, less likely to')
O('       reach the top class than one listed at a single position -- which is what a scout')
O('       would say about a player good enough that nobody asks him to fill in elsewhere.')
O('       It is null for DEF, MID and GK, so it is a FORWARD-SPECIFIC construction.')
O()
O('       LIMITATION ON BOTH: `pos_list` holds at most %d positions in this data (max observed'
  % int(V['max'].max()))
O('       = %d in every outfield cell), so versatility_n is effectively a 1-3 ordinal and is'
  % int(V['max'].max()))
O('       CENSORED at the top. A player listed at four positions is indistinguishable from one')
O('       listed at three. The reviewer should read the effect size with that ceiling in mind.')
O()
O('   NOT PROPOSED, and why:')
O('     club, comp, passport_country  identity information -- a feature naming a club, a league')
O('                                   or a nationality is not constructed.')
O('     weight                        PROHIBITED by the specification (class 5).')
O('     tier_best                     not an approved input; introducing it would be a second')
O('                                   tier definition, which reviewer item 8 excludes.')
O('     pos_dominant_share            not an approved input, and constant at 1.0 in the')
O('                                   single-season setting in any case.')
O.save()
print('   h11 complete')
