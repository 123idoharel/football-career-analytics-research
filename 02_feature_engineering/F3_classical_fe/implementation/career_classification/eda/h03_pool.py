# -*- coding: utf-8 -*-
"""
H03 -- THE CANDIDATE FEATURE POOL, WITH ASSOCIATION EVIDENCE.

WHAT THIS SCRIPT IS, AND WHAT IT DELIBERATELY IS NOT
  It CONSTRUCTS a broad pool of candidate engineered features and measures, for each one, its
  ASSOCIATION with the career-classification target across all three class contrasts, beside the
  association of each of its own components.

  It does NOT ask whether adding the feature improves any model. That is feature selection and
  assessment of incremental contribution, which happen later and separately. A candidate is kept in
  the pool when it is (a) professionally meaningful, (b) motivated by a relationship measured in
  h01 or h02, and (c) definable on an acceptable share of rows. A weak association is recorded, not
  used to delete the candidate.

EVERY FAMILY'S MOTIVATION IS MEASURED, NOT ASSUMED
  S  shares               h02.5: a subtype correlates with its parent total at mean |rho| 0.43;
                          the share strips that volume component out. Part II 2.1: PC1 is role.
  V  successful volume    h02.3: volume and efficiency are not aligned in 54 of 62 action families,
                          so neither number alone describes the player.
  D  observed - expected  same-unit differences; the vocabulary carries both terms separately.
  R  intensity ratios     h02.4: professional areas are largely independent, so a ratio ACROSS two
                          areas expresses something neither carries.
  A  area aggregates      h02.2: tight non-part-whole pairs are one dimension measured twice.
  E  exposure shape       Part II 5.4: exposure moderates; minutes and matches are separate facts.
  M  economic shape       h01.4 and Part II 5.1.
  T  transformations      h01.1/h01.4: skew, and measured linear readability.

NO POPULATION REFERENCE ANYWHERE. Every definition is arithmetic on one player's own observed
values -- a ratio, a product, a difference or a sum. No percentile, no z-score, no cohort mean.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from _deep import (EV, POS, VER, CONTRASTS, Out, load, metrics, mcol, delta_ci_p, bh_fdr,
                   min_detectable_delta, spearman, fmt, valid)

O = Out('h03_pool.txt')
O.head('H03 -- THE CANDIDATE FEATURE POOL')
O('   Development rows only. ASSOCIATION evidence only -- no selection statistic appears here.')

# Every candidate definition now lives in _pool.py, imported here and by h04/h09/h10/h11,
# so one feature cannot be defined two ways in two files.
from _pool import MIN_COV, build, rr  # noqa: E402

# ---------------------------------------------------------------- evaluate the pool
O.head('3.1 BUILDING AND SCORING THE POOL')
ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        cands = build(ver, pos, d)
        comp_cache = {}
        for name, (vals, comps, fam, defn, motiv) in cands.items():
            cvg = float(np.mean(~np.isnan(vals)))
            row = dict(version=ver, pos=pos, candidate=name, family=fam, definition=defn,
                       motivation=motiv, components='; '.join(comps), n_components=len(comps),
                       coverage=cvg, rho_ord=spearman(vals, y))
            for a, b, tag in [('Regular', 'Elite', 'RE'), ('Elite', 'Superstar', 'ES'),
                              ('Regular', 'Superstar', 'RS')]:
                ii = d.final_class.eq(b).values
                jj = d.final_class.eq(a).values
                r = delta_ci_p(vals[ii], vals[jj])
                row['d_' + tag] = r['delta']
                row['lo_' + tag] = r['lo']
                row['hi_' + tag] = r['hi']
                row['p_' + tag] = r['p']
                row['floor_' + tag] = min_detectable_delta(r['n_a'], r['n_b'])
            # the components, on the same footing
            ds, rs_, corr = [], [], []
            for c in comps:
                key = (ver, pos, c)
                if key not in comp_cache:
                    cv = mcol(d, c)
                    ii = d.final_class.eq('Superstar').values
                    jj = d.final_class.eq('Regular').values
                    comp_cache[key] = (delta_ci_p(cv[ii], cv[jj], n_boot=300)['delta'],
                                       spearman(cv, y), cv)
                cd, cr, cv = comp_cache[key]
                if cd == cd:
                    ds.append(abs(cd))
                if cr == cr:
                    rs_.append(abs(cr))
                rc = spearman(vals, cv)
                if rc == rc:
                    corr.append(abs(rc))
            best_d = max(ds) if ds else np.nan
            mean_d = float(np.mean(ds)) if ds else np.nan
            row['best_component_dRS'] = best_d
            row['mean_component_dRS'] = mean_d
            row['best_component_rho'] = max(rs_) if rs_ else np.nan
            row['gain_dRS'] = abs(row['d_RS']) - best_d if row['d_RS'] == row['d_RS'] else np.nan
            row['gain_vs_mean'] = abs(row['d_RS']) - mean_d \
                if row['d_RS'] == row['d_RS'] else np.nan
            row['gain_rho'] = abs(row['rho_ord']) - (max(rs_) if rs_ else np.nan) \
                if row['rho_ord'] == row['rho_ord'] else np.nan
            # NOVELTY: how much of the candidate is already its own components. A derived quantity
            # that correlates weakly with every ingredient expresses something they do not, which
            # is the question a CONSTRUCTION stage asks -- distinct from "is it more associated".
            row['max_rho_with_component'] = max(corr) if corr else np.nan
            row['novelty'] = (1.0 - max(corr)) if corr else np.nan
            ROWS.append(row)
C = pd.DataFrame(ROWS)
for tag in ['RE', 'ES', 'RS']:
    C['q_' + tag] = np.nan
    for key, g in C.groupby(['version', 'pos']):
        C.loc[g.index, 'q_' + tag] = bh_fdr(g['p_' + tag].values)
    C['est_' + tag] = ((C['q_' + tag] < 0.05)
                       & ((C['lo_' + tag] > 0) | (C['hi_' + tag] < 0))
                       & (C['d_' + tag].abs() >= C['floor_' + tag]))
C['in_pool'] = C.coverage >= MIN_COV
C.to_csv(os.path.join(EV, 'h03_pool.csv'), index=False, encoding='utf-8-sig')

O('   candidate-cells built      : %s' % format(len(C), ',d'))
O('   distinct candidates        : %s' % format(C.candidate.nunique(), ',d'))
O('   definable on >= %.0f%% of rows: %s (%.3f)'
  % (MIN_COV * 100, format(int(C.in_pool.sum()), ',d'), float(C.in_pool.mean())))
O()
O('   %-6s %-34s %9s %9s %11s'
  % ('family', 'what it is', 'candidates', 'cells', 'median cov'))
O('-' * 104)
FAMN = {'S': 'composition shares', 'V': 'successful volume', 'R': 'intensity ratios',
        'D': 'observed minus expected', 'A': 'same-unit sums', 'E': 'exposure shape',
        'M': 'economic shape', 'T': 'transformations'}
for f in ['S', 'V', 'R', 'D', 'A', 'E', 'M', 'T']:
    g = C[C.family == f]
    if not len(g):
        continue
    O('   %-6s %-34s %9d %9d %11s'
      % (f, FAMN[f], g.candidate.nunique(), len(g), fmt(g.coverage.median(), 4)))

# ---------------------------------------------------------------- 3.2 association
O.head('3.2 ASSOCIATION WITH THE TARGET, AND AGAINST THE CANDIDATE\'S OWN COMPONENTS')
O('   gain_dRS  |delta| of the candidate on Regular|Superstar MINUS the best |delta| among its own')
O('             components. Positive = the constructed quantity is more associated with the')
O('             outcome than any single ingredient it was built from.')
O('   novelty   1 - max |rho(candidate, its own components)|. HIGH means the derived quantity is')
O('             not a restatement of any ingredient: it expresses something they do not.')
O()
O('   TWO CAVEATS ON gain_dRS, BOTH OF WHICH MATTER FOR READING THE TABLES BELOW.')
O('   (1) The baseline is a MAXIMUM over components, so it is biased upward -- the larger of two')
O('       noisy estimates exceeds either on average even when nothing differs. A mean-component')
O('       comparison is reported beside it.')
O('   (2) The statistic is fair only when the components are COMMENSURABLE. Where one component is')
O('       a dominant variable -- market value separates at |delta| 0.75 -- any derived quantity')
O('       will show a large negative gain, and that says nothing against it. Market-value growth')
O('       is not a worse version of market value; it is a different quantity. For such candidates')
O('       NOVELTY, not gain, is the construction-relevant statistic.')
O()
IP = C[C.in_pool]
O('   %-6s %-24s %7s %9s %9s %9s %9s %9s'
  % ('family', 'what it is', 'cells', 'med|dRS|', 'gain', 'vs mean', 'gain>0', 'novelty'))
O('-' * 104)
FS = []
for f in ['S', 'V', 'R', 'D', 'A', 'E', 'M', 'T']:
    g = IP[IP.family == f]
    if not len(g):
        continue
    s = dict(family=f, name=FAMN[f], cells=len(g),
             median_absdRS=float(g.d_RS.abs().median()),
             mean_gain=float(g.gain_dRS.mean()),
             mean_gain_vs_mean=float(g.gain_vs_mean.mean()),
             gain_pos=float((g.gain_dRS > 0).mean()),
             mean_novelty=float(g.novelty.mean()),
             established_RS=int(g.est_RS.sum()), established_ES=int(g.est_ES.sum()),
             established_RE=int(g.est_RE.sum()))
    O('   %-6s %-24s %7d %9s %9s %9s %9.3f %9s'
      % (f, FAMN[f], len(g), fmt(s['median_absdRS'], 3), fmt(s['mean_gain'], 4),
         fmt(s['mean_gain_vs_mean'], 4), s['gain_pos'], fmt(s['mean_novelty'], 3)))
    FS.append(s)
F = pd.DataFrame(FS)
F.to_csv(os.path.join(EV, 'h03_family_summary.csv'), index=False, encoding='utf-8-sig')
O()
O('   pooled: %d of %d candidate-cells have a LARGER target association than their best'
  % (int((IP.gain_dRS > 0).sum()), len(IP)))
O('   component (%.3f); %d are established on Regular|Superstar, %d on Elite|Superstar.'
  % (float((IP.gain_dRS > 0).mean()), int(IP.est_RS.sum()), int(IP.est_ES.sum())))

# ---------------------------------------------------------------- 3.3 the leaders
O.head('3.3 THE CANDIDATES THAT BEAT THEIR OWN COMPONENTS MOST CLEARLY')
O('   Averaged over the cells in which each is defined, with the number of positions in which the')
O('   gain is positive. Position is the replication axis (Part II 1.2).')
O()
AGG = IP.groupby('candidate').agg(
    family=('family', 'first'), definition=('definition', 'first'),
    motivation=('motivation', 'first'), cells=('candidate', 'size'),
    coverage=('coverage', 'mean'), mean_absdRS=('d_RS', lambda s: float(s.abs().mean())),
    best_comp=('best_component_dRS', 'mean'), mean_gain=('gain_dRS', 'mean'),
    gain_vs_mean=('gain_vs_mean', 'mean'), novelty=('novelty', 'mean'),
    mean_absdES=('d_ES', lambda s: float(s.abs().mean())),
    gain_pos=('gain_dRS', lambda s: int((s > 0).sum())),
    est_RS=('est_RS', 'sum'), est_ES=('est_ES', 'sum'), est_RE=('est_RE', 'sum')).reset_index()
pospos = IP[IP.gain_dRS > 0].groupby('candidate').pos.nunique()
AGG['positions_with_gain'] = AGG.candidate.map(pospos).fillna(0).astype(int)
AGG = AGG.sort_values('mean_gain', ascending=False)
AGG.to_csv(os.path.join(EV, 'h03_candidate_summary.csv'), index=False, encoding='utf-8-sig')

O('   %-42s %5s %8s %8s %8s %8s %4s %4s'
  % ('candidate', 'cells', 'mn|dRS|', 'bestcomp', 'gain', 'novelty', 'pos', 'est'))
O('-' * 104)
for r in AGG.head(28).itertuples():
    O('   %-42s %5d %8s %8s %8s %8s %4d %4d'
      % (r.candidate[:42], r.cells, fmt(r.mean_absdRS, 3), fmt(r.best_comp, 3),
         fmt(r.mean_gain, 4), fmt(r.novelty, 3), r.positions_with_gain,
         int(r.est_RS + r.est_ES)))
O()
O('   THE SAME POOL RANKED BY NOVELTY -- what a candidate expresses that its ingredients do not.')
O('   Several quantities with a large NEGATIVE gain sit at the top here, which is the point of')
O('   reporting both: they are not weaker versions of their components, they are different')
O('   quantities. Nothing is removed from the pool on either statistic.')
O()
O('   %-42s %5s %8s %8s %8s %8s %4s %4s'
  % ('candidate', 'cells', 'mn|dRS|', 'bestcomp', 'gain', 'novelty', 'pos', 'est'))
O('-' * 104)
for r in AGG.sort_values('novelty', ascending=False).head(18).itertuples():
    O('   %-42s %5d %8s %8s %8s %8s %4d %4d'
      % (r.candidate[:42], r.cells, fmt(r.mean_absdRS, 3), fmt(r.best_comp, 3),
         fmt(r.mean_gain, 4), fmt(r.novelty, 3), r.positions_with_gain,
         int(r.est_RS + r.est_ES)))
O()
O('   And the twelve with the weakest association comparison, reported so the pool is not quietly')
O('   curated -- each is RETAINED, with its novelty beside it:')
for r in AGG.tail(12).itertuples():
    O('   %-42s %5d %8s %8s %8s %8s %4d %4d'
      % (r.candidate[:42], r.cells, fmt(r.mean_absdRS, 3), fmt(r.best_comp, 3),
         fmt(r.mean_gain, 4), fmt(r.novelty, 3), r.positions_with_gain,
         int(r.est_RS + r.est_ES)))

# ---------------------------------------------------------------- 3.4 by position
O.head('3.4 BY POSITION -- WHERE EACH FAMILY EARNS ITS CONSTRUCTION')
O('   mean gain over the best component, Regular|Superstar.')
O()
pv = IP.pivot_table(index='family', columns='pos', values='gain_dRS', aggfunc='mean')
pv = pv.reindex(columns=[p for p in POS if p in pv.columns])
O('   %-6s %-26s %11s %11s %11s %11s' % ('family', 'what it is', 'GK', 'DEF', 'MID', 'FWD'))
O('-' * 104)
for f in pv.index:
    O('   %-6s %-26s %11s %11s %11s %11s'
      % (f, FAMN.get(f, ''), fmt(pv.loc[f].get('GK'), 4), fmt(pv.loc[f].get('DEF'), 4),
         fmt(pv.loc[f].get('MID'), 4), fmt(pv.loc[f].get('FWD'), 4)))
pv.to_csv(os.path.join(EV, 'h03_family_by_position.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 3.5 Elite|Superstar
O.head('3.5 CANDIDATES THAT REACH THE ELITE|SUPERSTAR STEP')
O('   Part II 3.2 found the raw vocabulary is mostly ELITE-STEP -- good at telling a professional')
O('   from a good one and blind to greatness. A constructed feature that separates Elite from')
O('   Superstar is therefore worth more than its effect size alone suggests.')
O()
es = IP[IP.est_ES].sort_values('d_ES', key=abs, ascending=False)
O('   %d candidate-cells are established on Elite|Superstar.' % len(es))
O('   %-16s %-5s %-38s %9s %18s'
  % ('version', 'pos', 'candidate', 'delta', '[95% CI]'))
for r in es.head(25).itertuples():
    O('   %-16s %-5s %-38s %9s [%6s,%6s]'
      % (r.version.replace('classification_', 'V'), r.pos, r.candidate[:38],
         fmt(r.d_ES, 3), fmt(r.lo_ES, 3), fmt(r.hi_ES, 3)))
es.to_csv(os.path.join(EV, 'h03_elite_superstar.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 3.6 transformations
O.head('3.6 THE TRANSFORMATION FAMILY NEEDS A DIFFERENT STATISTIC')
O('   A rank statistic is invariant to a monotone transform, so delta and rho are IDENTICAL for a')
O('   log and its raw field -- family T shows a gain of exactly zero by construction, and that is')
O('   not evidence against it. The relevant question is LINEAR readability.')
O()
O('   %-16s %-5s %-18s %12s %12s %10s'
  % ('version', 'pos', 'field', '|r| raw', '|r| log', 'gain'))
O('-' * 104)
TR = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        for f in ['mv_end_eur', 'mv_start_eur']:
            v = mcol(d, f)
            ok = (~np.isnan(v)) & (v > 0)
            if ok.sum() < 40:
                continue
            a = abs(float(pearsonr(v[ok], y[ok])[0]))
            b = abs(float(pearsonr(np.log(v[ok]), y[ok])[0]))
            TR.append(dict(version=ver, pos=pos, field=f, r_raw=a, r_log=b, gain=b - a))
            if f == 'mv_end_eur':
                O('   %-16s %-5s %-18s %12s %12s %10s'
                  % (ver.replace('classification_', 'V'), pos, f, fmt(a, 4), fmt(b, 4),
                     fmt(b - a, 4)))
T = pd.DataFrame(TR)
T.to_csv(os.path.join(EV, 'h03_transform.csv'), index=False, encoding='utf-8-sig')
O()
O('   log improves linear readability in %d of %d field-cells; mean gain %s.'
  % (int((T.gain > 0).sum()), len(T), fmt(T.gain.mean(), 4)))
O('   -> Family T is retained in the pool as a REPRESENTATION option, carrying this evidence and')
O('      its own caveat: the market-value signal lives in the extreme upper tail, which a log')
O('      compresses. The decision is a representation choice for the modelling stage, not an')
O('      information claim.')

O.head('WHAT H03 DELIVERS')
O('   A pool of %d distinct candidate features, %d candidate-cells, every one carrying:'
  % (C.candidate.nunique(), len(C)))
O('     * an exact arithmetic definition on one player\'s own observed values')
O('     * the measured relationship in h01 or h02 that motivated it')
O('     * coverage, and association with all three class contrasts with bootstrap intervals')
O('     * the same association for each of its own components, and the difference')
O('   %d of %d candidate-cells associate with the outcome MORE strongly than any single component'
  % (int((IP.gain_dRS > 0).sum()), len(IP)))
O('   they are built from. No candidate has been removed for a weak association.')
O.save()
