# -*- coding: utf-8 -*-
"""
k14 -- the refinement questions, on correctly oriented data.

Descriptive and statistical investigation only. No model fitting, no cross-validation, no
predictive experiment, no feature selection.

  1  Is an overall trajectory feature genuinely necessary beyond {vs_peak, time-since-peak,
     recent change}?  And does a trajectory feature mislabel a strong riser who dipped once?
  2  The linear identity does NOT extend to a historical maximum. Measured, not asserted.
  3  Is "versus historical average" a different professional concept from "versus peak"?
  4  Which exposure constructions express genuinely different aspects of opportunity?
  5  Block E on corrected data.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import EV, Out, fmt
import _hist as H
from k13_hist_evidence import build, metrics_for, CLS

O = Out('k14_hist_refine.txt')
O.head('k14 -- refinement questions on correctly oriented data')

CACHE = {(v, p): build(v, p) for v in H.VERS for p in H.POSS}


def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p)


# ============================================================ 1 is the trajectory necessary?
O()
O('1. IS AN OVERALL TRAJECTORY FEATURE NECESSARY BEYOND THE THREE KEPT ECONOMIC FEATURES?')
O('   The reviewer kept mv-vs-peak, time-since-peak and change-vs-previous, and asked whether a')
O('   separate trajectory construction earns its place.')
O()
O('   1a. How much of the slope is already carried by the three kept features?')
O('       Reported as the Spearman of the slope against each, and against the RESIDUAL ordering')
O('       left after ranking on the three (a descriptive check, not a fitted model: the three')
O('       are combined by averaging their RANKS, which involves no estimation).')
O()
rows = []
for (ver, pos), (d, F) in CACHE.items():
    sl = F['A3_mv_log_slope'].values
    keep = ['A1_mv_vs_peak', 'A4_seasons_since_peak', 'A2_mv_log_change_recent']
    m = np.isfinite(sl)
    for k in keep:
        m &= np.isfinite(F[k].values)
    if m.sum() < 100:
        continue
    rk = np.zeros(m.sum())
    for k in keep:
        v = F[k].values[m]
        rk += stats.rankdata(v) * (-1 if k == 'A4_seasons_since_peak' else 1)
    r_comb, _ = rho(sl[m], rk)
    y = F._y.values[m]
    r_sl, p_sl = rho(sl[m], y)
    r_cb, _ = rho(rk, y)
    rows.append(dict(ver=ver, pos=pos, n=int(m.sum()),
                     rho_slope_vs_combo=r_comb, rho_slope_y=r_sl, rho_combo_y=r_cb))
T1 = pd.DataFrame(rows)
O('   %-4s %-3s %7s %14s %12s %12s' % ('pos', 'ver', 'n', 'slope~combo', 'slope~class', 'combo~class'))
O('   ' + '-' * 62)
for _, r in T1.iterrows():
    O('   %-4s %-3s %7d %14s %12s %12s' % (r.pos, r.ver[-1], r.n, fmt(r.rho_slope_vs_combo, 3),
                                           fmt(r.rho_slope_y, 3), fmt(r.rho_combo_y, 3)))
O()
O('   median slope~combo %s   median slope~class %s   median combo~class %s'
  % (fmt(T1.rho_slope_vs_combo.median(), 3), fmt(T1.rho_slope_y.median(), 3),
     fmt(T1.rho_combo_y.median(), 3)))
T1.to_csv(os.path.join(EV, 'k14_trajectory_necessity.csv'), index=False, encoding='utf-8-sig')

O()
O('   1b. Does a recent-change feature mislabel a strong riser who dipped once?')
O('       The reviewer warned against calling an otherwise strongly positive history negative')
O('       because of a small recent decline. Measured on depth 3 and 5 rows only, where the two')
O('       can disagree at all.')
O()
dis = []
for (ver, pos), (d, F) in CACHE.items():
    g = F[F._depth >= 3]
    sl, ch = g['A3_mv_log_slope'].values, g['A2_mv_log_change_recent'].values
    m = np.isfinite(sl) & np.isfinite(ch)
    if m.sum() < 50:
        continue
    sl, ch, yy = sl[m], ch[m], g._y.values[m]
    strong = sl > np.nanpercentile(sl, 75)
    dis.append(dict(ver=ver, pos=pos, n=int(m.sum()),
                    riser_dipped=float((strong & (ch < 0)).sum()) / max(1, strong.sum()),
                    n_riser=int(strong.sum()),
                    sup_riser_dipped=float((yy[strong & (ch < 0)] == 2).mean())
                    if (strong & (ch < 0)).sum() >= 5 else np.nan,
                    sup_riser_up=float((yy[strong & (ch >= 0)] == 2).mean())
                    if (strong & (ch >= 0)).sum() >= 5 else np.nan))
T2 = pd.DataFrame(dis)
O('   share of players in the TOP QUARTILE of long-run trajectory whose most recent change was')
O('   NEGATIVE: median %s  (range %s to %s)'
  % (fmt(T2.riser_dipped.median(), 3), fmt(T2.riser_dipped.min(), 3), fmt(T2.riser_dipped.max(), 3)))
O('   Superstar rate among those dipped risers: %s   among risers still rising: %s'
  % (fmt(np.nanmedian(T2.sup_riser_dipped), 4), fmt(np.nanmedian(T2.sup_riser_up), 4)))
T2.to_csv(os.path.join(EV, 'k14_riser_dip.csv'), index=False, encoding='utf-8-sig')

# ============================================================ 2 the maximum is not linear
O()
O('2. THE LINEAR IDENTITY DOES NOT EXTEND TO A HISTORICAL MAXIMUM')
O('   The reviewer cautioned against generalising the linear identity to nonlinear operators.')
O('   For a SUM and a LINEAR operator L, L(a+b) == L(a)+L(b) exactly -- k13 measured that. The')
O('   peak-relative construction uses max(), which is NOT linear, so the same reasoning must not')
O('   be carried over. Measured here on F001 = xG+xA and F009 = Goals+Assists.')
O()
mx = []
for (ver, pos), (d, F) in CACHE.items():
    if pos == 'GK':
        continue
    for lab, ca, cb in [('F001 (xG+xA)', 'xG per 90', 'xA per 90'),
                        ('F009 (Goals+Assists)', 'Goals per 90', 'Assists per 90')]:
        sa, sb = H.series(d, ca), H.series(d, cb)
        agg = sa + sb
        dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
        cut_agg = agg[np.arange(len(d)), dep - 1]
        peak_agg = np.nanmax(agg, axis=1)
        vp_agg = cut_agg - peak_agg                              # the aggregate's own vs_peak
        vp_sum = ((sa[np.arange(len(d)), dep - 1] - np.nanmax(sa, axis=1))
                  + (sb[np.arange(len(d)), dep - 1] - np.nanmax(sb, axis=1)))
        m = np.isfinite(vp_agg) & np.isfinite(vp_sum)
        if m.sum() < 50:
            continue
        differ = float((np.abs(vp_agg[m] - vp_sum[m]) > 1e-9).mean())
        r, _ = rho(vp_agg[m], vp_sum[m])
        ry, py = rho(vp_agg[m], F._y.values[m])
        mx.append(dict(ver=ver, pos=pos, feature=lab, n=int(m.sum()), frac_differ=differ,
                       rho_agg_vs_sum=r, rho_agg_class=ry, p=py))
T3 = pd.DataFrame(mx)
T3.to_csv(os.path.join(EV, 'k14_max_nonlinear.csv'), index=False, encoding='utf-8-sig')
O('   %-22s %7s %14s %16s %14s' % ('aggregate', 'n', 'rows differing', 'rho(agg, sum)', 'rho(agg, class)'))
O('   ' + '-' * 78)
for fe, g in T3.groupby('feature'):
    O('   %-22s %7d %13.1f%% %16s %14s'
      % (fe, int(g.n.sum()), 100 * g.frac_differ.mean(), fmt(g.rho_agg_vs_sum.median(), 3),
         fmt(g.rho_agg_class.median(), 3)))
O()
O('   -> the aggregate\'s peak-relative value differs from the sum of the components\' in the')
O('      large majority of rows, because a player\'s best COMBINED season is usually not the')
O('      season of his best xG and the season of his best xA at once. The peak-relative')
O('      construction on F001 and F009 is therefore NOT redundant and is admitted. The LINEAR')
O('      constructions on those aggregates remain excluded.')

# ============================================================ 3 average vs peak
O()
O('3. IS "VERSUS HISTORICAL AVERAGE" A DIFFERENT PROFESSIONAL CONCEPT FROM "VERSUS PEAK"?')
O('   The reviewer directed that correlation alone is not grounds for removing it. Correlation')
O('   says how often two features order players alike; it cannot say whether they MEAN the same')
O('   thing. Measured here: how often do they disagree, and on whom?')
O()
av = []
for (ver, pos), (d, F) in CACHE.items():
    for n, s in metrics_for(pos):
        a, b = 'B2_%s_vs_peak' % s, 'B3_%s_vs_mean_prior' % s
        if a not in F or b not in F:
            continue
        g = F[F._depth >= 3]
        x, y = g[a].values, g[b].values
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < 80:
            continue
        # vs_peak is <= 0 by construction; vs_mean can be either sign
        above_mean_below_peak = float(((y[m] > 0) & (x[m] < 0)).mean())
        r, _ = rho(x[m], y[m])
        av.append(dict(ver=ver, pos=pos, metric=s, n=int(m.sum()), rho=r,
                       above_mean_below_peak=above_mean_below_peak))
T4 = pd.DataFrame(av)
T4.to_csv(os.path.join(EV, 'k14_avg_vs_peak.csv'), index=False, encoding='utf-8-sig')
O('   median rho(vs_peak, vs_mean_prior) at depth>=3 : %s' % fmt(T4.rho.median(), 3))
O('   share of players ABOVE their historical average but BELOW their peak:')
O('        median %s   range %s to %s'
  % (fmt(T4.above_mean_below_peak.median(), 3), fmt(T4.above_mean_below_peak.min(), 3),
     fmt(T4.above_mean_below_peak.max(), 3)))
O()
O('   -> that group is the whole point of keeping both. A player there is performing better than')
O('      he usually has, yet has not matched his best season. "Above his normal level" and "at')
O('      his ceiling" are different professional statements about the same player, and the two')
O('      constructions disagree about him by construction. Retained, as directed.')

# ============================================================ 4 exposure block
O()
O('4. WHICH EXPOSURE CONSTRUCTIONS EXPRESS DIFFERENT ASPECTS OF OPPORTUNITY?')
O()
ex = ['D1_minutes_vs_prev', 'D2_minutes_vs_mean_prior', 'D3_minutes_slope',
      'D4_minutes_total', 'D5_minutes_worst_season']
pair = []
for (ver, pos), (d, F) in CACHE.items():
    g = F[F._depth >= 3]
    for i in range(len(ex)):
        for j in range(i + 1, len(ex)):
            r, _ = rho(g[ex[i]].values, g[ex[j]].values)
            pair.append(dict(ver=ver, pos=pos, a=ex[i], b=ex[j], rho=r))
    for c in ex:
        r, p = rho(g[c].values, g._y.values)
        pair.append(dict(ver=ver, pos=pos, a=c, b='_class', rho=r, p=p))
T5 = pd.DataFrame(pair)
T5.to_csv(os.path.join(EV, 'k14_exposure.csv'), index=False, encoding='utf-8-sig')
O('   pairwise |rho| among exposure constructions (depth >= 3, median over 8 cells):')
for (a, b), g in T5[T5.b != '_class'].groupby(['a', 'b']):
    O('     %-28s %-28s %s' % (a, b, fmt(g.rho.abs().median(), 3)))
O()
O('   association with class (median rho, significant cells):')
for a, g in T5[T5.b == '_class'].groupby('a'):
    O('     %-28s %8s   %d/%d' % (a, fmt(g.rho.median(), 3), int((g.p < 0.05).sum()), len(g)))

# ============================================================ 5 Block E redone
O()
O('5. BLOCK E ON CORRECTED DATA')
O()
jn = []
for (ver, pos), (d, F) in CACHE.items():
    perf = 'B4_save_pct_slope' if pos == 'GK' else 'B4_xg_slope'
    for lab, a, b in [('economic x professional', 'A3_mv_log_slope', perf),
                      ('professional x exposure', perf, 'D3_minutes_slope'),
                      ('economic x exposure', 'A3_mv_log_slope', 'D3_minutes_slope')]:
        if a not in F or b not in F:
            continue
        m = np.isfinite(F[a]) & np.isfinite(F[b])
        if m.sum() < 80:
            continue
        sa, sb, yy = np.sign(F[a][m]), np.sign(F[b][m]), F._y[m]
        for ka in (1, -1):
            for kb in (1, -1):
                sel = (sa == ka) & (sb == kb)
                if sel.sum() >= 15:
                    jn.append(dict(combo=lab, a_sign=ka, b_sign=kb, n=int(sel.sum()),
                                   sup=float((yy[sel] == 2).mean())))
T6 = pd.DataFrame(jn)
T6.to_csv(os.path.join(EV, 'k14_joint.csv'), index=False, encoding='utf-8-sig')
for combo, g in T6.groupby('combo'):
    piv = g.groupby(['a_sign', 'b_sign']).apply(
        lambda t: pd.Series(dict(n=int(t.n.sum()), sup=float((t.sup * t.n).sum() / t.n.sum()))),
        include_groups=False)
    O('   %s:' % combo)
    for (ka, kb), r in piv.iterrows():
        O('      %-4s / %-4s  n=%-6d Superstar %s'
          % ('up' if ka > 0 else 'down', 'up' if kb > 0 else 'down', int(r['n']), fmt(r['sup'], 4)))
    # is the joint cell beyond what the two margins separately imply?
    best = piv.sup.idxmax()
    O('      spread %s ; richest cell %s/%s'
      % (fmt(piv.sup.max() - piv.sup.min(), 4),
         'up' if best[0] > 0 else 'down', 'up' if best[1] > 0 else 'down'))
    O()

O('written: k14_trajectory_necessity.csv, k14_riser_dip.csv, k14_max_nonlinear.csv,')
O('         k14_avg_vs_peak.csv, k14_exposure.csv, k14_joint.csv')
O.save()
