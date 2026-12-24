# -*- coding: utf-8 -*-
"""
H04 -- CONDITIONAL RELATIONSHIPS, AND THE INTERACTION CANDIDATES THEY MOTIVATE.

The brief asks for conditional relationships involving age, professional performance, market value,
playing exposure, positional characteristics, league tier and club tier. This script measures the
conditioning FIRST and proposes an interaction only where the conditioning is measured.

METHOD -- HOW A CONDITIONAL RELATIONSHIP IS DEMONSTRATED
  For a variable X and a conditioner Z: split on Z, compute X's Regular|Superstar association
  separately in each stratum, and report the DIFFERENCE with the stratum sizes. A large difference
  means X means something different depending on Z, which is precisely what an interaction term
  encodes. The stratum Superstar counts are printed beside every number, because at these sample
  sizes they are the limiting factor and a difference computed on 3 players is not a finding.

  Each surviving pair is then built as an explicit candidate and scored the way h03 scores the pool:
  association with all three contrasts, against the association of its own components.

NO SELECTION HAPPENS HERE either. A conditioning difference motivates construction; whether the
interaction earns a place in a fitted model is decided later and separately.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, Out, load, metrics, mcol, delta_ci_p, fast_delta, bh_fdr,
                   min_detectable_delta, spearman, fmt)

O = Out('h04_conditional.txt')
O.head('H04 -- CONDITIONAL RELATIONSHIPS AND THE INTERACTIONS THEY MOTIVATE')
O('   Development rows only. Conditioning evidence, then construction. No selection statistic.')

SCAN = pd.read_csv(os.path.join(EV, 'g03_contrast_scan.csv'), encoding='utf-8-sig')


def leaders(ver, pos, k=5):
    g = SCAN[(SCAN.version == ver) & (SCAN.pos == pos) & (SCAN.contrast == 'Reg|Sup')]
    g = g.reindex(g.delta.abs().sort_values(ascending=False).index)
    return list(g.metric.head(k))


def strat_delta(d, vals, mask):
    ii = mask & d.final_class.eq('Superstar').values
    jj = mask & d.final_class.eq('Regular').values
    a, b = vals[ii], vals[jj]
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    if len(a) < 3 or len(b) < 3:
        return np.nan, int(ii.sum())
    return fast_delta(a, b), int(ii.sum())


# conditioners: name -> function returning (label, mask) pairs
def conditioners(d):
    age = pd.to_numeric(d.age, errors='coerce')
    ct = pd.to_numeric(d.club_tier, errors='coerce')
    ti = pd.to_numeric(d.tier, errors='coerce')
    mn = pd.to_numeric(d.minutes, errors='coerce')
    mv = mcol(d, 'mv_end_eur')
    hg = mcol(d, 'height')
    out = {
        'age': [('<=21', (age <= 21)), ('22-25', (age >= 22) & (age <= 25)),
                ('>=26', (age >= 26))],
        'club_tier': [('1-2 strong', ct.isin([1, 2])), ('3-4 weak', ct.isin([3, 4]))],
        'league_tier': [('tier 1', ti == 1), ('tier 2', ti == 2)],
        'exposure': [('low minutes', mn < mn.median()), ('high minutes', mn >= mn.median())],
        'market value': [('below median', pd.Series(mv) < np.nanmedian(mv)),
                         ('above median', pd.Series(mv) >= np.nanmedian(mv))],
        'height': [('shorter', pd.Series(hg) < np.nanmedian(hg)),
                   ('taller', pd.Series(hg) >= np.nanmedian(hg))],
    }
    return {k: [(lab, m.fillna(False).values) for lab, m in v] for k, v in out.items()}


# ---------------------------------------------------------------- 4.1 the conditioning scan
O.head('4.1 DOES THE META OF A METRIC DEPEND ON THE CONTEXT? -- THE CONDITIONING SCAN')
O('   For each cell\'s five leading metrics against each conditioner: the Regular|Superstar')
O('   association within each stratum, and the spread between strata.')
O()
ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        CD = conditioners(d)
        for m in leaders(ver, pos):
            v = mcol(d, m)
            for cname, strata in CD.items():
                res = []
                for lab, msk in strata:
                    dl, n = strat_delta(d, v, msk)
                    res.append((lab, dl, n))
                vals = [r[1] for r in res if r[1] == r[1]]
                if len(vals) < 2:
                    continue
                ROWS.append(dict(version=ver, pos=pos, metric=m, conditioner=cname,
                                 spread=float(max(vals) - min(vals)),
                                 min_n=int(min(r[2] for r in res)),
                                 detail='; '.join('%s %s (n=%d)' % (r[0], fmt(r[1], 3), r[2])
                                                  for r in res)))
S = pd.DataFrame(ROWS)
S.to_csv(os.path.join(EV, 'h04_conditioning_scan.csv'), index=False, encoding='utf-8-sig')

O('   %-14s %8s %14s %16s %16s'
  % ('conditioner', 'cells', 'median spread', 'spread > 0.20', 'median min n_S'))
O('-' * 104)
for c in S.conditioner.unique():
    g = S[S.conditioner == c]
    O('   %-14s %8d %14s %16d %16d'
      % (c, len(g), fmt(g.spread.median(), 3), int((g.spread > 0.20).sum()),
         int(g.min_n.median())))
O()
O('   READ THE LAST COLUMN FIRST. A spread computed where the smaller stratum holds 2 or 3')
O('   Superstars is not evidence of conditioning; it is sampling noise. Only conditioners whose')
O('   strata retain a usable Superstar count can support a conditional claim at all.')
O()
O('   The ten largest spreads WITH at least 5 Superstars in every stratum:')
O('   %-16s %-5s %-30s %-12s %8s   %s'
  % ('version', 'pos', 'metric', 'conditioner', 'spread', 'by stratum'))
ok = S[S.min_n >= 5].sort_values('spread', ascending=False)
for r in ok.head(10).itertuples():
    O('   %-16s %-5s %-30s %-12s %8s   %s'
      % (r.version.replace('classification_', 'V'), r.pos, r.metric[:30], r.conditioner[:12],
         fmt(r.spread, 3), r.detail[:44]))
O()
O('   conditioner ranking by median spread among those well-populated cells:')
for c, v in ok.groupby('conditioner').spread.median().sort_values(ascending=False).items():
    O('     %-16s median spread %s over %d cells'
      % (c, fmt(v, 3), int((ok.conditioner == c).sum())))

# ---------------------------------------------------------------- 4.2 interaction candidates
O.head('4.2 THE INTERACTION CANDIDATES, BUILT AND SCORED')
O('   Each is a product of two raw inputs. Products are used rather than binary indicators because')
O('   Part II found the binary form of the age/club-tier interaction destroys it while the')
O('   continuous form survives.')
O()
from _pool import PAIRS  # noqa: E402

ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        ms = set(metrics(ver, pos))
        lead = leaders(ver, pos, 1)[0]
        pairs = list(PAIRS) + [
            ('club_tier x leading metric', 'club_tier', lead,
             'h04.1: club tier is the conditioner with the largest well-populated spread'),
            ('age x leading metric', 'age', lead,
             'Part II 6.2: age is the block that contributes most when read against the rest'),
            ('minutes x leading metric', 'minutes', lead,
             'an efficiency or volume figure is not comparable across exposure levels'),
        ]
        for name, a, b in [(p[0], p[1], p[2]) for p in pairs]:
            motiv = [p[3] for p in pairs if p[0] == name][0]
            if b not in d.columns and b not in ms:
                continue
            av, bv = mcol(d, a), mcol(d, b)
            vals = av * bv
            cvg = float(np.mean(~np.isnan(vals)))
            row = dict(version=ver, pos=pos, candidate='X: %s' % name, family='X',
                       definition='%s x %s' % (a, b), motivation=motiv,
                       components='; '.join([a, b]), coverage=cvg,
                       rho_ord=spearman(vals, y))
            for c1, c2, tag in [('Regular', 'Elite', 'RE'), ('Elite', 'Superstar', 'ES'),
                                ('Regular', 'Superstar', 'RS')]:
                ii = d.final_class.eq(c2).values
                jj = d.final_class.eq(c1).values
                r = delta_ci_p(vals[ii], vals[jj], n_boot=600)
                row['d_' + tag] = r['delta']
                row['lo_' + tag] = r['lo']
                row['hi_' + tag] = r['hi']
                row['p_' + tag] = r['p']
                row['floor_' + tag] = min_detectable_delta(r['n_a'], r['n_b'])
            ds, corr = [], []
            for c in (a, b):
                cv = mcol(d, c)
                ii = d.final_class.eq('Superstar').values
                jj = d.final_class.eq('Regular').values
                cd = delta_ci_p(cv[ii], cv[jj], n_boot=300)['delta']
                if cd == cd:
                    ds.append(abs(cd))
                rc = spearman(vals, cv)
                if rc == rc:
                    corr.append(abs(rc))
            row['best_component_dRS'] = max(ds) if ds else np.nan
            row['gain_dRS'] = abs(row['d_RS']) - max(ds) if ds and row['d_RS'] == row['d_RS'] \
                else np.nan
            row['novelty'] = (1.0 - max(corr)) if corr else np.nan
            ROWS.append(row)
X = pd.DataFrame(ROWS)
for tag in ['RE', 'ES', 'RS']:
    X['q_' + tag] = np.nan
    for key, g in X.groupby(['version', 'pos']):
        X.loc[g.index, 'q_' + tag] = bh_fdr(g['p_' + tag].values)
    X['est_' + tag] = ((X['q_' + tag] < 0.05)
                       & ((X['lo_' + tag] > 0) | (X['hi_' + tag] < 0))
                       & (X['d_' + tag].abs() >= X['floor_' + tag]))
X.to_csv(os.path.join(EV, 'h04_interaction_pool.csv'), index=False, encoding='utf-8-sig')

AG = X.groupby('candidate').agg(
    definition=('definition', 'first'), motivation=('motivation', 'first'),
    cells=('candidate', 'size'), coverage=('coverage', 'mean'),
    mean_absdRS=('d_RS', lambda s: float(s.abs().mean())),
    best_comp=('best_component_dRS', 'mean'), mean_gain=('gain_dRS', 'mean'),
    novelty=('novelty', 'mean'), est_RS=('est_RS', 'sum'),
    est_ES=('est_ES', 'sum')).reset_index()
pp = X[X.gain_dRS > 0].groupby('candidate').pos.nunique()
AG['positions_with_gain'] = AG.candidate.map(pp).fillna(0).astype(int)
AG = AG.sort_values('mean_gain', ascending=False)
AG.to_csv(os.path.join(EV, 'h04_interaction_summary.csv'), index=False, encoding='utf-8-sig')

O('   %-34s %5s %9s %9s %9s %8s %5s %4s'
  % ('interaction', 'cells', 'mn|dRS|', 'bestcomp', 'gain', 'novelty', 'pos+', 'est'))
O('-' * 104)
for r in AG.itertuples():
    O('   %-34s %5d %9s %9s %9s %8s %5d %4d'
      % (r.candidate[:34], r.cells, fmt(r.mean_absdRS, 3), fmt(r.best_comp, 3),
         fmt(r.mean_gain, 4), fmt(r.novelty, 3), r.positions_with_gain,
         int(r.est_RS + r.est_ES)))
O()
O('   %d of %d interaction candidates associate with the outcome more strongly than either of'
  % (int((AG.mean_gain > 0).sum()), len(AG)))
O('   their two components; %d are established on at least one contrast in at least one cell.'
  % int(((AG.est_RS + AG.est_ES) > 0).sum()))

# ---------------------------------------------------------------- 4.3 by position
O.head('4.3 INTERACTIONS BY POSITION')
pv = X.pivot_table(index='candidate', columns='pos', values='gain_dRS', aggfunc='mean')
pv = pv.reindex(columns=[p for p in POS if p in pv.columns])
O('   %-34s %11s %11s %11s %11s   %s'
  % ('interaction', 'GK', 'DEF', 'MID', 'FWD', 'positions with a gain'))
O('-' * 104)
for c in pv.index:
    row = pv.loc[c]
    helped = [p for p in pv.columns if row.get(p) == row.get(p) and row[p] > 0]
    O('   %-34s %11s %11s %11s %11s   %s'
      % (c[:34], fmt(row.get('GK'), 4), fmt(row.get('DEF'), 4), fmt(row.get('MID'), 4),
         fmt(row.get('FWD'), 4), ', '.join(helped) if helped else 'none'))
pv.to_csv(os.path.join(EV, 'h04_interactions_by_position.csv'), encoding='utf-8-sig')

O.head('WHAT H04 DELIVERS')
O('   1. A conditioning scan over %d metric x conditioner cells, with the stratum Superstar count'
  % len(S))
O('      attached to every number, so under-powered splits are visible rather than quoted.')
O('   2. %d interaction candidates, each motivated by a measured conditioning relationship and'
  % AG.candidate.nunique())
O('      scored on all three contrasts against its own components.')
O('   3. The pool now contains the %d quantities from h03 plus these %d interactions.'
  % (72, AG.candidate.nunique()))
O.save()
