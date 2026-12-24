# -*- coding: utf-8 -*-
"""
m13 -- conditional structure, direction, and the diagnosis of the rejected D5.

Four questions, in order of how much they constrain the proposal:

  1  Why is the progressive share of passing NEGATIVELY associated with future value?  The review
     rejected D5 for want of a professional account of its direction.  Either one exists in the
     data or the family should not be re-proposed.
  2  Which metrics change their association with the target depending on age, current valuation,
     playing role or competitive level?  A characteristic that pays off only for the young, or
     only at the top of the market, is a different feature from one that pays off everywhere.
  3  Where is the relationship with the target genuinely non-linear?
  4  Which accuracy rates vary enough for an accuracy-weighted volume to be more than its volume?
     (The D6 / D7 lesson, applied before proposing rather than after.)

Development rows only.  Nothing is fitted for prediction, nothing is selected.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import math

import numpy as np
import pandas as pd

import _mv as M
import _x as X
from _x import OF_FAMILY, partial_rho

LOG = M.Log('_m13.log')
NULL = pd.read_csv(os.path.join(M.EVID, 'm04_null.csv'))


def thr(pos, h=1):
    return float(NULL[(NULL.pos == pos) & (NULL.horizon == h)].null_p95.iloc[0])


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), d[c].to_numpy(float), np.nan)


def ctx(d):
    age = col(d, 'age')
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)
    return age, lv


# =============================================================================================
LOG.head('1  THE DIRECTION OF THE PROGRESSIVE SHARE  (why D5 came out negative)')
# =============================================================================================
LOG("""
  D5 = `Progressive passes per 90` / `Passes per 90`.  Measured: rho = -0.125 (DEF), -0.102 (MID)
  with the +1y target.  A share of a player's passing that goes forward is professionally a good
  thing, so a negative sign needs an account before the family can be proposed again.

  Hypothesis stated before measuring: the share is high for players who pass LITTLE and LONG --
  centre-backs clearing, players in low-possession sides, players in weaker divisions.  It is
  therefore a proxy for role and team style rather than for quality, and the negative sign is the
  market pricing that role, not penalising progression.

  Three predictions follow, each falsifiable here:
    (a) the share correlates NEGATIVELY with passing volume and POSITIVELY with long-pass share;
    (b) it correlates negatively with the current valuation and with competitive level;
    (c) holding age and valuation fixed, the sign weakens or reverses -- because what is left is
        progression at a given price, which should not be punished.
""")
rows = []
for pos in M.OUTFIELD:
    d = M.load(pos, 'single')
    age, lv = ctx(d)
    pp, ps = col(d, 'Progressive passes per 90'), col(d, 'Passes per 90')
    share = np.where(ps > 0, pp / ps, np.nan)
    longsh = np.where(ps > 0, col(d, 'Long passes per 90') / ps, np.nan)
    t = M.target_mask(d, 1).to_numpy()
    y = d['y_1'].to_numpy(float)
    rows.append(dict(
        pos=pos, n=int((t & np.isfinite(share)).sum()),
        rho_target=M.spearman(share[t], y[t]),
        partial_age_value=partial_rho(share[t], y[t], [age[t], lv[t]]),
        vs_passes=M.spearman(share, ps),
        vs_long_share=M.spearman(share, longsh),
        vs_avg_pass_length=M.spearman(share, col(d, 'Average pass length, m')),
        vs_value=M.spearman(share, lv),
        vs_tier=M.spearman(share, col(d, 'tier')),
        vs_age=M.spearman(share, age),
        vs_minutes=M.spearman(share, col(d, 'minutes')),
        vs_accurate_passes=M.spearman(share, col(d, 'Accurate passes, %'))))
D5 = pd.DataFrame(rows)
M.out('m13_d5_diagnosis.csv', D5)
LOG(D5.to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('  (tier is an ordinal where 1 is the STRONGEST division, so a positive rho against tier')
LOG('   means the share is higher in WEAKER divisions.)')

#  the same, inside role and tier strata
rows = []
for pos in M.OUTFIELD:
    d = M.load(pos, 'single')
    pp, ps = col(d, 'Progressive passes per 90'), col(d, 'Passes per 90')
    share = np.where(ps > 0, pp / ps, np.nan)
    t = M.target_mask(d, 1).to_numpy()
    y = d['y_1'].to_numpy(float)
    sub = d['pos_primary'].astype(str).to_numpy()
    for s in pd.Series(sub[t]).value_counts().head(5).index:
        m = t & (sub == s)
        if m.sum() < 300:
            continue
        rows.append(dict(pos=pos, stratum='role', level=s, n=int(m.sum()),
                         rho=M.spearman(share[m], y[m]),
                         median_share=float(np.nanmedian(share[m])),
                         median_passes=float(np.nanmedian(ps[m]))))
    tv = col(d, 'tier')
    for lo, hi, lab in [(1, 2, 'tiers 1-2'), (3, 4, 'tiers 3-4'), (5, 8, 'tiers 5-8')]:
        m = t & (tv >= lo) & (tv <= hi)
        if m.sum() < 300:
            continue
        rows.append(dict(pos=pos, stratum='tier', level=lab, n=int(m.sum()),
                         rho=M.spearman(share[m], y[m]),
                         median_share=float(np.nanmedian(share[m])),
                         median_passes=float(np.nanmedian(ps[m]))))
DS = pd.DataFrame(rows)
M.out('m13_d5_strata.csv', DS)
LOG('')
LOG('  the same association inside role and competitive-level strata:')
LOG(DS.to_string(index=False, float_format=lambda v: '%.4f' % v))

# =============================================================================================
LOG.head('2  CONDITIONAL ASSOCIATION -- WHO DOES A CHARACTERISTIC PAY OFF FOR?')
# =============================================================================================
LOG("""
  For every metric that clears the permutation floor on its PARTIAL association (m12), the
  association with the +1y target is recomputed inside strata of age, current valuation, role and
  competitive level.  Reported as the spread between the extreme strata, with the sign pattern.
""")
V = pd.read_csv(os.path.join(M.EVID, 'm12_metric_association.csv'))
ORDER = {'age': ['<=21', '22-24', '25-27', '28+'],
         'valuation': ['Q1 cheap', 'Q2', 'Q3', 'Q4 dear'],
         'tier': ['tiers 1-2', 'tiers 3-4', 'tiers 5-8']}
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    age, lv = ctx(d)
    t = M.target_mask(d, 1).to_numpy()
    y = d['y_1'].to_numpy(float)
    tv = col(d, 'tier')
    sub = d['pos_primary'].astype(str).to_numpy()
    #  np.select sends rows that satisfy NO condition to the default, and a NaN satisfies none --
    #  so a missing age or tier would silently join the TOP band.  Each band is therefore blanked
    #  back out where its source is not finite, and '' is never an iterated level.
    aband = np.where(np.isfinite(age),
                     np.select([age <= 21, age <= 24, age <= 27],
                               ['<=21', '22-24', '25-27'], '28+'), '')
    vq = pd.qcut(pd.Series(lv), 4, labels=['Q1 cheap', 'Q2', 'Q3', 'Q4 dear'],
                 duplicates='drop').astype(str).to_numpy()
    vq = np.where(np.isfinite(lv), vq, '')
    tband = np.where(np.isfinite(tv),
                     np.select([tv <= 2, tv <= 4], ['tiers 1-2', 'tiers 3-4'], 'tiers 5-8'), '')
    roles = pd.Series(sub[t]).value_counts()
    roles = roles[roles >= 500].index.tolist()
    keep = V[(V.pos == pos) & (V.horizon == 1) & (V.rho_partial_age_value.abs() > thr(pos))]
    for _, r in keep.iterrows():
        x = col(d, r['column'])
        for sname, lab in [('age', aband), ('valuation', vq), ('tier', tband),
                           ('role', np.where(np.isin(sub, roles), sub, '(other)'))]:
            vals, ns = {}, {}
            for lev in pd.unique(lab[t]):
                if lev == '' or (sname == 'role' and lev == '(other)'):
                    continue
                m = t & (lab == lev)
                if m.sum() < 250:
                    continue
                vals[lev] = M.spearman(x[m], y[m])
                ns[lev] = int(m.sum())
            v = {k: q for k, q in vals.items() if np.isfinite(q)}
            if len(v) < 2:
                continue
            lo_k = min(v, key=v.get)
            hi_k = max(v, key=v.get)
            #  For an ORDERED conditioner, a spread between two extreme strata can be a small-cell
            #  artefact; a gradient that moves monotonically through every stratum cannot be, as
            #  easily.  `trend` is the rank correlation of the per-stratum rho against the
            #  stratum's position in the natural order, so +-1 means a clean gradient.
            trend = np.nan
            if sname in ORDER:
                seq = [v[k] for k in ORDER[sname] if k in v]
                if len(seq) >= 3:
                    trend = M.spearman(np.arange(len(seq), dtype=float), np.array(seq))
            rows.append(dict(pos=pos, column=r['column'], family=OF_FAMILY[r['column']],
                             conditioner=sname, levels=len(v),
                             spread=float(v[hi_k] - v[lo_k]), trend=trend,
                             sign_flip=bool(v[hi_k] > 0 > v[lo_k]),
                             min_level=lo_k, min_rho=float(v[lo_k]), min_n=ns[lo_k],
                             max_level=hi_k, max_rho=float(v[hi_k]), max_n=ns[hi_k],
                             overall=float(r['rho'])))
CD = pd.DataFrame(rows)
M.out('m13_conditional.csv', CD)
LOG('  %d scans (metric x conditioner x position)' % len(CD))
LOG('')
LOG(CD.groupby(['conditioner', 'pos']).agg(
    n=('spread', 'size'), median_spread=('spread', 'median'),
    flips=('sign_flip', 'sum')).to_string(float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the twelve widest conditional spreads, which are the candidates for an interaction:')
for _, r in CD.sort_values('spread', ascending=False).head(12).iterrows():
    LOG('    %-4s %-34s by %-10s  %s %+.3f (n=%d)  ->  %s %+.3f (n=%d)'
        % (r['pos'], r['column'][:34], r['conditioner'], r['min_level'], r['min_rho'],
           r['min_n'], r['max_level'], r['max_rho'], r['max_n']))

LOG('')
LOG('  A wide spread between two strata is cheap; a MONOTONE gradient through all of them is not.')
LOG('  Ordered conditioners with |trend| = 1 and a spread above the position noise floor:')
#  Under a random ordering of k strata the chance of a monotone sequence is 2/k!, so the count is
#  only interesting against that baseline: 1/3 for the three tier bands, 1/12 for the four age or
#  valuation bands.  Without this the 108 below would look like a finding and might be chance.
ordered = CD[CD.trend.notna()].copy()
ordered['floor'] = ordered.pos.map(thr) * 2
wide = ordered[ordered.spread > ordered.floor]
for lab, sub in [('all ordered scans', ordered), ('spread > 2x noise floor', wide)]:
    exp = float(sum(n * 2 / math.factorial(int(k))
                    for k, n in sub.levels.value_counts().items()))
    obs = int((sub.trend.abs() >= 0.999).sum())
    LOG('  %-24s n=%4d  monotone %3d  expected by chance %5.1f  ratio %.2f'
        % (lab, len(sub), obs, exp, obs / exp if exp else np.nan))
mono = wide[wide.trend.abs() >= 0.999]
LOG('')
LOG('  by conditioner (observed vs chance), spread-filtered:')
for cnd, sub in wide.groupby('conditioner'):
    exp = float(sum(n * 2 / math.factorial(int(k))
                    for k, n in sub.levels.value_counts().items()))
    obs = int((sub.trend.abs() >= 0.999).sum())
    LOG('      %-10s levels=%-6s n=%3d  monotone %3d  chance %5.1f  ratio %.2f'
        % (cnd, sorted(sub.levels.unique()), len(sub), obs, exp,
           obs / exp if exp else np.nan))
LOG('')
for _, r in mono.sort_values('spread', ascending=False).head(20).iterrows():
    #  trend < 0 means rho FALLS along the natural order, so the first stratum holds max_rho.
    first, last = ((r['max_rho'], r['min_rho']) if r['trend'] < 0
                   else (r['min_rho'], r['max_rho']))
    LOG('    %-4s %-36s by %-10s  %+.3f -> %+.3f  (trend %+.0f)'
        % (r['pos'], r['column'][:36], r['conditioner'], first, last, r['trend']))
M.out('m13_monotone.csv', mono)

# =============================================================================================
LOG.head('3  NON-LINEARITY')
# =============================================================================================
LOG("""
  Curvature in rank space: the extra share of variance a quadratic in rank(x) explains over a
  linear one.  Computed against the target directly, for every metric clearing the partial floor.
  Rank space makes the statistic invariant to monotone transforms, so it speaks to the SHAPE of
  the relationship, not to the scale of the input.
""")
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    keep = V[(V.pos == pos) & (V.horizon == 1) & (V.rho_partial_age_value.abs() > thr(pos))]
    for _, r in keep.iterrows():
        x = col(d, r['column'])
        for h in M.HORIZONS:
            t = M.target_mask(d, h).to_numpy()
            y = d['y_%d' % h].to_numpy(float)
            cu = M.curvature(x[t], y[t])
            rows.append(dict(pos=pos, column=r['column'], family=OF_FAMILY[r['column']],
                             horizon=h, curvature=cu, rho=M.spearman(x[t], y[t])))
CU = pd.DataFrame(rows)
M.out('m13_curvature.csv', CU)
LOG('  median curvature by family (+1y):')
LOG(CU[CU.horizon == 1].pivot_table(index='family', columns='pos',
                                    values='curvature').to_string(
    float_format=lambda v: '%.5f' % v))
LOG('')
LOG('  the ten largest, with the decile profile of the worst offender:')
top = CU[CU.horizon == 1].sort_values('curvature', ascending=False).head(10)
for _, r in top.iterrows():
    LOG('    %-4s %-44s curvature %.5f  rho %+.4f'
        % (r['pos'], r['column'][:44], r['curvature'], r['rho']))
if len(top):
    r = top.iloc[0]
    d = M.load(r['pos'], 'single')
    t = M.target_mask(d, 1).to_numpy()
    p = M.binned(col(d, r['column'])[t], d['y_1'].to_numpy(float)[t], q=10)
    if p is not None:
        LOG('')
        LOG('    %s / %s decile profile of the mean target:' % (r['pos'], r['column']))
        LOG('      ' + '  '.join('%+.3f' % q for q in p[1]))

# =============================================================================================
LOG.head('4  WHICH RATES VARY ENOUGH TO WEIGHT A VOLUME BY')
# =============================================================================================
LOG("""
  An accuracy-weighted volume (volume x rate) is its volume under another name whenever the rate
  barely varies.  D6 failed that way and D7 passed.  Every volume/rate pair in the vocabulary is
  screened here BEFORE anything is proposed, by the coefficient of variation of each side.
""")
PAIRS = [
    ('Passes per 90', 'Accurate passes, %'),
    ('Forward passes per 90', 'Accurate forward passes, %'),
    ('Long passes per 90', 'Accurate long passes, %'),
    ('Short / medium passes per 90', 'Accurate short / medium passes, %'),
    ('Vertical passes per 90', 'Accurate vertical passes, %'),
    ('Back passes per 90', 'Accurate back passes, %'),
    ('Progressive passes per 90', 'Accurate progressive passes, %'),
    ('Passes to final third per 90', 'Accurate passes to final third, %'),
    ('Passes to penalty area per 90', 'Accurate passes to penalty area, %'),
    ('Through passes per 90', 'Accurate through passes, %'),
    ('Smart passes per 90', 'Accurate smart passes, %'),
    ('Crosses per 90', 'Accurate crosses, %'),
    ('Dribbles per 90', 'Successful dribbles, %'),
    ('Duels per 90', 'Duels won, %'),
    ('Aerial duels per 90', 'Aerial duels won, %'),
    ('Offensive duels per 90', 'Offensive duels won, %'),
    ('Defensive duels per 90', 'Defensive duels won, %'),
    ('Shots per 90', 'Shots on target, %'),
]
rows = []
for pos in M.POS:
    vocab = set(M.metrics(pos, 'single'))
    d = M.load(pos, 'single')
    for vol, rate in PAIRS:
        if vol not in vocab or rate not in vocab:
            continue
        a, b = col(d, vol), col(d, rate)
        ok = np.isfinite(a) & np.isfinite(b)
        if ok.sum() < 200:
            continue
        prod = a * b / 100.0
        rows.append(dict(pos=pos, volume=vol, rate=rate, n=int(ok.sum()),
                         cv_volume=float(np.nanstd(a[ok]) / np.nanmean(a[ok])),
                         cv_rate=float(np.nanstd(b[ok]) / np.nanmean(b[ok])),
                         cv_ratio=float((np.nanstd(b[ok]) / np.nanmean(b[ok]))
                                        / (np.nanstd(a[ok]) / np.nanmean(a[ok]))),
                         rho_product_volume=M.spearman(prod[ok], a[ok]),
                         rho_product_rate=M.spearman(prod[ok], b[ok]),
                         discordant_vs_volume=X.discordant_exact(prod, a)[0]))
PR = pd.DataFrame(rows)
M.out('m13_rate_screen.csv', PR)
LOG(PR.sort_values('cv_ratio', ascending=False).to_string(
    index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  a weighted volume is worth proposing only where the product is not the volume: the')
LOG('  measured threshold from the first round was a discordant share of about 0.08.')
good = PR[PR.discordant_vs_volume > 0.08]
LOG('  %d of %d pairs clear it.' % (len(good), len(PR)))

LOG('')
LOG('m13 complete')
LOG.save()
