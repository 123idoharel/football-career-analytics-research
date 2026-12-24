# -*- coding: utf-8 -*-
"""
F05 -- INTERACTIONS, RATIOS AND CANDIDATE PROFESSIONAL COMPOSITES.

WHAT IS INVESTIGATED AND WHY
  F01-F04 established the constraints (2-5 inputs per Superstar; a dominant volume axis; context
  confounding concentrated in MID; age as a conditioning variable; market value as a dominant
  external assessment). This script tests whether specific DERIVED quantities, each with a stated
  professional rationale, carry class information that the raw metrics do not.

  NOTHING HERE IS A FEATURE DECISION. Each quantity is computed only to measure its separation and
  its incremental behaviour, so that the recommendations in the report rest on evidence rather than
  plausibility. No derived column is written to any dataset.

  THE DECISIVE TEST IS INCREMENTAL, NOT MARGINAL. Because market value separates the classes more
  strongly than any performance metric, a professional quantity earns its place only if it still
  separates WITHIN market-value strata. That is measured for every candidate.

  Families tested:
    5.1  OVER-PERFORMANCE AGAINST EXPECTATION  (Goals - xG, Assists - xA)
    5.2  COMPOSITION SHARES                    (what fraction of activity is of a given type)
    5.3  EFFICIENCY PER INVOLVEMENT            (output relative to opportunity)
    5.4  AGE-CONDITIONED PERFORMANCE           (the interaction validated in F04.1)
    5.5  AREA COMPOSITES                       (pooled within the coherent areas only)
    5.6  INCREMENTAL VALUE OVER MARKET VALUE   (the decisive test, applied to all of the above)

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import _common as C

O = C.Out('f05_composites.txt')
O.head('F05 -- INTERACTIONS, RATIOS AND CANDIDATE PROFESSIONAL COMPOSITES')


def safe_ratio(num, den, min_den):
    """Ratio defined only where the denominator is professionally meaningful; NaN otherwise."""
    d = den.where(den >= min_den)
    return num / d


def build(d, p):
    """Every candidate derived quantity for one cell. Returns {name: (series, rationale)}."""
    g = {}

    def has(*cols):
        return all(c in d.columns for c in cols)

    # ---- 5.1 over-performance against expectation
    if has('Goals per 90', 'xG per 90'):
        g['overperf_goals'] = (d['Goals per 90'] - d['xG per 90'],
                               'finishing above or below chance quality')
    if has('Assists per 90', 'xA per 90'):
        g['overperf_assists'] = (d['Assists per 90'] - d['xA per 90'],
                                 'team conversion of the chances created')
    if has('Prevented goals per 90',):
        g['gk_prevented'] = (d['Prevented goals per 90'],
                             'saves above expectation -- the GK analogue')

    # ---- 5.2 composition shares
    if has('Long passes per 90', 'Passes per 90'):
        g['share_long_passes'] = (safe_ratio(d['Long passes per 90'], d['Passes per 90'], 10),
                                  'distribution style: directness of passing')
    if has('Forward passes per 90', 'Passes per 90'):
        g['share_forward_passes'] = (safe_ratio(d['Forward passes per 90'],
                                                d['Passes per 90'], 10),
                                     'progressive intent per pass played')
    if has('Progressive passes per 90', 'Passes per 90'):
        g['share_progressive'] = (safe_ratio(d['Progressive passes per 90'],
                                             d['Passes per 90'], 10),
                                  'share of passing that advances play')
    if has('Offensive duels per 90', 'Duels per 90'):
        g['share_offensive_duels'] = (safe_ratio(d['Offensive duels per 90'],
                                                 d['Duels per 90'], 3),
                                      'duelling orientation: attacking vs defending')
    if has('Passes to penalty area per 90', 'Passes to final third per 90'):
        g['penetration_ratio'] = (safe_ratio(d['Passes to penalty area per 90'],
                                             d['Passes to final third per 90'], 1),
                                  'how far final-third entries are carried')

    # ---- 5.3 efficiency per involvement
    if has('Goals per 90', 'Shots per 90'):
        g['goals_per_shot'] = (safe_ratio(d['Goals per 90'], d['Shots per 90'], 0.5),
                               'finishing efficiency on a volume-guarded denominator')
    if has('xG per 90', 'Touches in box per 90'):
        g['xg_per_box_touch'] = (safe_ratio(d['xG per 90'], d['Touches in box per 90'], 1),
                                 'quality of positions taken inside the box')
    if has('Shots per 90', 'Touches in box per 90'):
        g['shots_per_box_touch'] = (safe_ratio(d['Shots per 90'], d['Touches in box per 90'], 1),
                                    'willingness to shoot from box presence')
    if has('xA per 90', 'Passes to penalty area per 90'):
        g['xa_per_box_pass'] = (safe_ratio(d['xA per 90'],
                                           d['Passes to penalty area per 90'], 0.5),
                                'danger created per ball into the box')
    if has('Successful attacking actions per 90', 'Touches in box per 90',
           'Offensive duels per 90'):
        g['attacking_output_per_engagement'] = (
            safe_ratio(d['Successful attacking actions per 90'],
                       d['Offensive duels per 90'] + d['Touches in box per 90'], 2),
            'conversion of attacking engagement into successful action')
    if has('Key passes per 90', 'Passes per 90'):
        g['key_pass_rate'] = (safe_ratio(d['Key passes per 90'], d['Passes per 90'], 10),
                              'chance creation per pass played')

    # ---- 5.4 age-conditioned performance
    base = {'GK': 'Accurate passes, %', 'DEF': 'Passes per 90',
            'MID': 'Received passes per 90', 'FWD': 'Shots per 90'}[p]
    if base in d.columns:
        z = d[base].astype(float)
        g['perf_x_young'] = (z * (d.age <= 22).astype(float),
                             'the same performance produced at 22 or younger')
        g['perf_per_age'] = (safe_ratio(z, d.age.astype(float), 16),
                             'performance relative to age reached')

    # ---- 5.5 area composites (coherent areas only, per F02.4)
    circ = [c for c in ['Passes per 90', 'Short / medium passes per 90', 'Received passes per 90',
                        'Back passes per 90'] if c in d.columns]
    if len(circ) >= 3:
        r = pd.concat([d[c].rank(pct=False) for c in circ], axis=1).mean(axis=1)
        g['composite_circulation'] = (r, 'pooled ball-circulation involvement (rank-averaged '
                                         'WITHIN this development sample, diagnostic only)')
    dfn = [c for c in ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90',
                       'Successful defensive actions per 90'] if c in d.columns]
    if len(dfn) >= 3:
        r = pd.concat([d[c].rank(pct=False) for c in dfn], axis=1).mean(axis=1)
        g['composite_defending'] = (r, 'pooled defensive-action involvement (rank-averaged, '
                                       'diagnostic only)')
    return g


# ---------------------------------------------------------------- measure everything
def mv_stratified_delta(d, s, q=3):
    """Cliff's delta Superstar-vs-Regular within market-value terciles."""
    m = s.notna() & C.valid(d, 'mv_end_eur')
    if m.sum() < 60:
        return np.nan, 0
    dd = pd.DataFrame({'v': s[m], 'y': d.loc[m, 'y'], 'mv': d.loc[m, 'mv_end_eur']})
    try:
        dd['_g'] = pd.qcut(dd.mv, q, duplicates='drop')
    except ValueError:
        return np.nan, 0
    num, den, used = 0.0, 0.0, 0
    for _, gg in dd.groupby('_g', observed=True):
        a = gg.loc[gg.y == 2, 'v']
        b = gg.loc[gg.y == 0, 'v']
        if len(a) >= 2 and len(b) >= 5:
            dl = C.cliffs_delta(a, b)
            if not np.isnan(dl):
                num += len(gg) * dl
                den += len(gg)
                used += 1
    return (num / den if den else np.nan), used


RES = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        cands = build(d, p)
        # the strongest RAW metric in this cell, as the benchmark to beat
        best, bestd = None, 0.0
        for m in C.metrics(v, p):
            msk = C.valid(d, m)
            if msk.sum() < 40:
                continue
            dl = C.cliffs_delta(d.loc[msk & (d.y == 2), m], d.loc[msk & (d.y == 0), m])
            if not np.isnan(dl) and abs(dl) > abs(bestd):
                best, bestd = m, dl
        braw, nraw = mv_stratified_delta(d, d[best].where(C.valid(d, best)))
        RES.append({'version': v[-1], 'position': p, 'family': 'BENCHMARK (best raw metric)',
                    'quantity': best, 'rationale': 'strongest single raw separator in this cell',
                    'coverage': C.cov(d, best), 'd_SS_vs_Reg': bestd,
                    'd_within_mv': braw, 'mv_strata': nraw,
                    'mv_attenuation': (abs(bestd) - abs(braw)) / abs(bestd) if braw == braw else np.nan})
        for name, (s, why) in cands.items():
            s = pd.Series(s, index=d.index).replace([np.inf, -np.inf], np.nan).astype(float)
            cvg = float(s.notna().mean())
            if s.notna().sum() < 40:
                continue
            dl = C.cliffs_delta(s[d.y == 2], s[d.y == 0])
            wi, ns = mv_stratified_delta(d, s)
            fam = ('over-performance' if name.startswith(('overperf', 'gk_'))
                   else 'composition share' if name.startswith(('share_', 'penetration'))
                   else 'age-conditioned' if name.startswith('perf_')
                   else 'area composite' if name.startswith('composite_')
                   else 'efficiency per involvement')
            RES.append({'version': v[-1], 'position': p, 'family': fam, 'quantity': name,
                        'rationale': why, 'coverage': cvg, 'd_SS_vs_Reg': dl,
                        'd_within_mv': wi, 'mv_strata': ns,
                        'mv_attenuation': (abs(dl) - abs(wi)) / abs(dl)
                        if (wi == wi and dl and abs(dl) > 1e-9) else np.nan})
R = pd.DataFrame(RES)
R.to_csv(C.EV + '/f05_candidate_quantities.csv', index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- report
for fam in ['over-performance', 'composition share', 'efficiency per involvement',
            'age-conditioned', 'area composite']:
    O.head('%s' % fam.upper())
    sub = R[R.family == fam]
    if not len(sub):
        O('   (not constructible in any cell)')
        continue
    O('   %-4s %-4s %-32s %9s %9s %11s %9s'
      % ('ver', 'pos', 'quantity', 'coverage', 'd_SS_Reg', 'd_within_mv', 'atten'))
    O('-' * 104)
    for _, r in sub.sort_values(['quantity', 'version', 'position']).iterrows():
        O('   %-4s %-4s %-32s %9.4f %9s %11s %9s'
          % (r.version, r.position, r.quantity[:32], r.coverage, C.fmt(r.d_SS_vs_Reg, 3),
             C.fmt(r.d_within_mv, 3), C.fmt(r.mv_attenuation, 2)))
    O()
    rat = sub.groupby('quantity').rationale.first()
    for k, x in rat.items():
        O('     %-32s -- %s' % (k, x))

# ---------------------------------------------------------------- 5.6 the decisive test
O.head('5.6 THE DECISIVE TEST -- what still separates WITHIN market-value strata?')
O('   Market value separates the classes more strongly than any performance metric (F04.4). A')
O('   professional quantity therefore earns a place only if it retains separation among players')
O('   the market already values alike. Ranked by |d_within_mv|, candidates and benchmarks together.')
O()
for v in ['A', 'B']:
    for p in C.POS:
        sub = R[(R.version == v) & (R.position == p)].copy()
        sub = sub[sub.d_within_mv.notna()]
        if not len(sub):
            continue
        sub['a'] = sub.d_within_mv.abs()
        O('   --- Version %s / %s ---' % (v, p))
        for _, r in sub.sort_values('a', ascending=False).head(6).iterrows():
            tag = '<<< BENCHMARK' if r.family.startswith('BENCHMARK') else ''
            O('      %-34s d %7s -> within-mv %7s  (cov %.3f) %s'
              % (r.quantity[:34], C.fmt(r.d_SS_vs_Reg, 3), C.fmt(r.d_within_mv, 3),
                 r.coverage, tag))
        O()

O.head('5.7 WHICH CANDIDATES BEAT THE BENCHMARK WITHIN MARKET-VALUE STRATA?')
O('   A candidate "beats" the cell benchmark when its |d_within_mv| exceeds that of the strongest')
O('   raw metric in the same cell. This is the central constructive result of the EDA.')
O()
win = []
for v in ['A', 'B']:
    for p in C.POS:
        sub = R[(R.version == v) & (R.position == p)]
        bm = sub[sub.family.str.startswith('BENCHMARK')]
        if not len(bm) or pd.isna(bm.d_within_mv.iloc[0]):
            continue
        thr = abs(float(bm.d_within_mv.iloc[0]))
        cand = sub[~sub.family.str.startswith('BENCHMARK')]
        for _, r in cand.iterrows():
            if r.d_within_mv == r.d_within_mv and abs(r.d_within_mv) > thr:
                win.append({'version': v, 'position': p, 'quantity': r.quantity,
                            'family': r.family, 'coverage': r.coverage,
                            'd_within_mv': r.d_within_mv, 'benchmark_within_mv': thr,
                            'benchmark': bm.quantity.iloc[0]})
W = pd.DataFrame(win)
if len(W):
    W.to_csv(C.EV + '/f05_winners.csv', index=False, encoding='utf-8-sig')
    O('   %-4s %-4s %-32s %-26s %11s %11s %8s'
      % ('ver', 'pos', 'quantity', 'family', 'within_mv', 'benchmark', 'cov'))
    O('-' * 104)
    for _, r in W.reindex(W.d_within_mv.abs().sort_values(ascending=False).index).iterrows():
        O('   %-4s %-4s %-32s %-26s %11s %11s %8.3f'
          % (r.version, r.position, r.quantity[:32], r.family[:26],
             C.fmt(r.d_within_mv, 3), C.fmt(r.benchmark_within_mv, 3), r.coverage))
    O()
    O('   Frequency across the eight cells, by quantity:')
    for k, n in W.quantity.value_counts().items():
        O('      %-34s beats the benchmark in %d of 8 cells' % (k, n))
else:
    O('   (no candidate beats its cell benchmark)')

O.head('5.8 HONESTY CHECK -- does perf_per_age beat its own two ingredients?')
O('   perf_per_age combines two quantities that each separate the classes on their own: the base')
O('   metric (positive) and age (negative). It would be a false discovery to credit the ratio with')
O('   a signal that is merely the sum of its parts. The within-market-value delta of the ratio is')
O('   therefore compared against the within-market-value delta of each ingredient ALONE, measured')
O('   identically in the same cell.')
O()
O('   %-4s %-4s %-26s %12s %12s %12s %10s'
  % ('ver', 'pos', 'base metric', 'base alone', 'age alone', 'ratio', 'verdict'))
O('-' * 104)
HC = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        base = {'GK': 'Accurate passes, %', 'DEF': 'Passes per 90',
                'MID': 'Received passes per 90', 'FWD': 'Shots per 90'}[p]
        db, _ = mv_stratified_delta(d, d[base].where(C.valid(d, base)).astype(float))
        da, _ = mv_stratified_delta(d, d['age'].astype(float))
        dr, _ = mv_stratified_delta(d, (d[base].astype(float) / d['age'].astype(float)))
        bestpart = max(abs(db), abs(da))
        verdict = 'adds' if abs(dr) > bestpart + 0.02 else ('ties' if abs(dr) > bestpart - 0.02
                                                            else 'no gain')
        O('   %-4s %-4s %-26s %12s %12s %12s %10s'
          % (v[-1], p, base[:26], C.fmt(db, 3), C.fmt(da, 3), C.fmt(dr, 3), verdict))
        HC.append({'version': v[-1], 'position': p, 'base_metric': base,
                   'd_base_within_mv': db, 'd_age_within_mv': da, 'd_ratio_within_mv': dr,
                   'best_ingredient': bestpart, 'verdict': verdict})
pd.DataFrame(HC).to_csv(C.EV + '/f05_honesty.csv', index=False, encoding='utf-8-sig')
O()
O('   READ THIS CAREFULLY. Where the verdict is "no gain" or "ties", the ratio is NOT a discovery:')
O('   it is a repackaging of signals already available separately, and the two ingredients entered')
O('   as separate inputs would serve a model equally well while remaining interpretable. Only')
O('   where it genuinely "adds" is there evidence for the ratio FORM as opposed to the ingredients.')

O.head('SUMMARY OF F05')
O('   See the report for the interpretation; the evidence tables are f05_candidate_quantities.csv')
O('   and f05_winners.csv.')
O.save()
