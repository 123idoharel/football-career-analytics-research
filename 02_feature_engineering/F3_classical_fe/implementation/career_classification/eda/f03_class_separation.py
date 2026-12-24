# -*- coding: utf-8 -*-
"""
F03 -- WHAT SEPARATES SUPERSTAR, ELITE AND REGULAR.

WHAT IS INVESTIGATED AND WHY
  This is the central professional question: which raw information actually distinguishes the three
  career classes, and in what shape. Three sub-questions, each with a direct feature-engineering
  consequence:

    3.1  SEPARATION STRENGTH -- how strongly does each metric order the classes? Measured with
         Cliff's delta (nonparametric, bounded, no variance estimate needed) because Superstar
         cells hold 7-34 observations and several metrics are zero-inflated.
    3.2  MONOTONICITY -- does Elite sit BETWEEN Regular and Superstar, or does the metric only
         separate the extreme? A monotone metric supports a single ordered feature; a
         non-monotone one needs either a non-linear representation or a Superstar-specific term.
    3.3  THE CONFOUND -- Superstars play in stronger competitions and play more. If a metric's
         apparent separation disappears once tier and exposure are held fixed, then the metric is
         a proxy for CONTEXT, and a feature built from it will encode where a player plays rather
         than how well. This is tested by stratified re-estimation, not by regression adjustment,
         so that no functional form is imposed.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import _common as C

O = C.Out('f03_separation.txt')
O.head('F03 -- WHAT SEPARATES SUPERSTAR, ELITE AND REGULAR (development only)')

ROWS = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        for m in C.metrics(v, p) + [c for c in C.NONMETRIC if c in d.columns
                                    and c not in ('foot', 'pos_primary')]:
            msk = C.valid(d, m)
            if msk.sum() < 30:
                continue
            x = d.loc[msk, m].astype(float)
            yy = d.loc[msk, 'y']
            r = x[yy == 0]
            e = x[yy == 1]
            s = x[yy == 2]
            ROWS.append({
                'version': v[-1], 'position': p, 'metric': m,
                'kind': 'non-metric' if m in C.NONMETRIC else 'metric',
                'n_valid': int(msk.sum()), 'n_ss': int((yy == 2).sum()),
                'd_SS_vs_Reg': C.cliffs_delta(s, r),
                'd_Eli_vs_Reg': C.cliffs_delta(e, r),
                'd_SS_vs_Eli': C.cliffs_delta(s, e),
                'trend': C.spearman(x, yy),
                'med_Reg': float(r.median()) if len(r) else np.nan,
                'med_Eli': float(e.median()) if len(e) else np.nan,
                'med_SS': float(s.median()) if len(s) else np.nan})
S = pd.DataFrame(ROWS)
S.to_csv(C.EV + '/f03_class_separation.csv', index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 3.1 strength
O.head('3.1 SEPARATION STRENGTH -- the strongest ordered signals per cell')
O('   Cliff\'s delta: +1 means every Superstar exceeds every Regular, 0 means no separation.')
O('   |delta| >= 0.33 is conventionally a "medium" effect, >= 0.47 "large".')
O()
for v in ['A', 'B']:
    for p in C.POS:
        sub = S[(S.version == v) & (S.position == p)].copy()
        sub['abs_ss'] = sub.d_SS_vs_Reg.abs()
        top = sub.sort_values('abs_ss', ascending=False).head(10)
        O('   --- Version %s / %s  (n=%d, Superstars=%d) ---'
          % (v, p, int(sub.n_valid.max()), int(sub.n_ss.max())))
        O('   %-38s %9s %9s %9s %9s %7s'
          % ('metric', 'd_SS_Reg', 'd_Eli_Reg', 'd_SS_Eli', 'trend', 'n_val'))
        for _, r in top.iterrows():
            O('   %-38s %9s %9s %9s %9s %7d'
              % (r.metric[:38], C.fmt(r.d_SS_vs_Reg, 3), C.fmt(r.d_Eli_vs_Reg, 3),
                 C.fmt(r.d_SS_vs_Eli, 3), C.fmt(r.trend, 3), r.n_valid))
        O()

O('   How many metrics clear each effect threshold (Superstar vs Regular)?')
O('   %-6s %-5s %8s %10s %10s %10s' % ('ver', 'pos', 'tested', '|d|>=0.20', '|d|>=0.33', '|d|>=0.47'))
for v in ['A', 'B']:
    for p in C.POS:
        sub = S[(S.version == v) & (S.position == p) & (S['kind'] == 'metric')]
        a = sub.d_SS_vs_Reg.abs()
        O('   %-6s %-5s %8d %10d %10d %10d'
          % (v, p, len(sub), int((a >= 0.20).sum()), int((a >= 0.33).sum()),
             int((a >= 0.47).sum())))

# ---------------------------------------------------------------- 3.2 monotonicity
O.head('3.2 MONOTONICITY -- does Elite sit between Regular and Superstar?')
O('   Classified from the three medians. "monotone" = Regular < Elite < Superstar (or reversed);')
O('   "extreme-only" = Superstar separates but Elite does not (|d_Eli_Reg| < 0.10 while')
O('   |d_SS_Reg| >= 0.20); "non-monotone" = Elite lies outside the Regular-Superstar interval.')
O()
MN = []
for _, r in S[S['kind'] == 'metric'].iterrows():
    a, b, c = r.med_Reg, r.med_Eli, r.med_SS
    if any(pd.isna(x) for x in (a, b, c)):
        lab = 'undetermined'
    elif (a <= b <= c) or (a >= b >= c):
        lab = 'monotone'
    else:
        lab = 'non-monotone'
    if abs(r.d_SS_vs_Reg) >= 0.20 and abs(r.d_Eli_vs_Reg) < 0.10:
        lab = 'extreme-only'
    MN.append(lab)
SM = S[S['kind'] == 'metric'].copy()
SM['shape'] = MN
SM.to_csv(C.EV + '/f03_monotonicity.csv', index=False, encoding='utf-8-sig')
O('   %-6s %-5s %11s %14s %14s %14s'
  % ('ver', 'pos', 'monotone', 'non-monotone', 'extreme-only', 'undetermined'))
for v in ['A', 'B']:
    for p in C.POS:
        s = SM[(SM.version == v) & (SM.position == p)].shape_ if False else \
            SM[(SM.version == v) & (SM.position == p)]['shape'].value_counts()
        O('   %-6s %-5s %11d %14d %14d %14d'
          % (v, p, s.get('monotone', 0), s.get('non-monotone', 0), s.get('extreme-only', 0),
             s.get('undetermined', 0)))
O()
O('   Metrics that separate the EXTREME ONLY (Superstars differ, Elite do not) -- these argue')
O('   against a single ordered feature and for an explicit Superstar-shaped term:')
for v in ['A', 'B']:
    ex = SM[(SM.version == v) & (SM['shape'] == 'extreme-only')]
    ex = ex.reindex(ex.d_SS_vs_Reg.abs().sort_values(ascending=False).index).head(6)
    for _, r in ex.iterrows():
        O('   %-4s %-4s %-38s d_SS_Reg %7s  d_Eli_Reg %7s'
          % (v, r.position, r.metric[:38], C.fmt(r.d_SS_vs_Reg, 3), C.fmt(r.d_Eli_vs_Reg, 3)))

# ---------------------------------------------------------------- 3.3 the confound
O.head('3.3 THE CONTEXT CONFOUND -- is the signal performance, or is it where and how much?')
O('   Superstars are concentrated in stronger competitions and play more minutes. For each metric')
O('   the separation is re-estimated WITHIN strata of tier and within strata of minutes, and the')
O('   stratum-size-weighted average is compared with the pooled value. A large drop means the')
O('   pooled signal was carried by context, not by the metric.')
O()


def stratified_delta(d, m, by, bins):
    """Weighted mean Cliff's delta within strata of `by`, using only strata with >=2 of each group."""
    msk = C.valid(d, m) & d[by].notna()
    if msk.sum() < 40:
        return np.nan, 0
    dd = d[msk].copy()
    if bins is None:
        dd['_g'] = dd[by]
    else:
        try:
            dd['_g'] = pd.qcut(dd[by], bins, duplicates='drop')
        except ValueError:
            return np.nan, 0
    num, den, used = 0.0, 0.0, 0
    for g, gg in dd.groupby('_g', observed=True):
        s = gg.loc[gg.y == 2, m].astype(float)
        r = gg.loc[gg.y == 0, m].astype(float)
        if len(s) >= 2 and len(r) >= 5:
            dl = C.cliffs_delta(s, r)
            if not np.isnan(dl):
                w = len(gg)
                num += w * dl
                den += w
                used += 1
    return (num / den if den else np.nan), used


CONF = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        for m in C.metrics(v, p):
            pooled = S[(S.version == v[-1]) & (S.position == p) & (S.metric == m)]
            if not len(pooled):
                continue
            pd_ = float(pooled.d_SS_vs_Reg.iloc[0])
            if np.isnan(pd_) or abs(pd_) < 0.20:
                continue
            dt, nt = stratified_delta(d, m, 'tier', None)
            dm, nm = stratified_delta(d, m, 'minutes', 3)
            CONF.append({'version': v[-1], 'position': p, 'metric': m, 'pooled': pd_,
                         'within_tier': dt, 'tier_strata': nt,
                         'within_minutes': dm, 'minutes_strata': nm,
                         'tier_attenuation': (pd_ - dt) / pd_ if dt == dt and pd_ else np.nan,
                         'minutes_attenuation': (pd_ - dm) / pd_ if dm == dm and pd_ else np.nan})
CF = pd.DataFrame(CONF)
CF.to_csv(C.EV + '/f03_context_confound.csv', index=False, encoding='utf-8-sig')

O('   Attenuation summary over metrics with pooled |d| >= 0.20:')
O('   %-6s %-5s %8s %16s %18s %16s %18s'
  % ('ver', 'pos', 'metrics', 'median pooled', 'median within-tier', 'tier atten.',
     'minutes atten.'))
for v in ['A', 'B']:
    for p in C.POS:
        sub = CF[(CF.version == v) & (CF.position == p)]
        if not len(sub):
            continue
        O('   %-6s %-5s %8d %16s %18s %16s %18s'
          % (v, p, len(sub), C.fmt(sub.pooled.abs().median(), 3),
             C.fmt(sub.within_tier.abs().median(), 3),
             C.fmt(sub.tier_attenuation.median(), 3),
             C.fmt(sub.minutes_attenuation.median(), 3)))
O()
O('   Metrics whose separation COLLAPSES within tier (attenuation > 0.60) -- these are context')
O('   proxies and must not be read as professional quality:')
col = CF[CF.tier_attenuation > 0.60].sort_values('tier_attenuation', ascending=False)
for _, r in col.head(10).iterrows():
    O('   %-4s %-4s %-38s pooled %7s -> within-tier %7s  (atten %.2f)'
      % (r.version, r.position, r.metric[:38], C.fmt(r.pooled, 3), C.fmt(r.within_tier, 3),
         r.tier_attenuation))
if not len(col):
    O('   (none)')
O()
O('   Metrics that SURVIVE stratification (attenuation < 0.20 on both tier and minutes) -- these')
O('   are the professionally robust signals and the strongest candidates for feature construction:')
sur = CF[(CF.tier_attenuation < 0.20) & (CF.minutes_attenuation < 0.20)].copy()
sur['ab'] = sur.pooled.abs()
for _, r in sur.sort_values('ab', ascending=False).head(14).iterrows():
    O('   %-4s %-4s %-38s pooled %7s  within-tier %7s  within-min %7s'
      % (r.version, r.position, r.metric[:38], C.fmt(r.pooled, 3), C.fmt(r.within_tier, 3),
         C.fmt(r.within_minutes, 3)))

O.head('SUMMARY OF F03')
O('   Written for the report; see the three sub-sections for the quantitative detail.')
O.save()
