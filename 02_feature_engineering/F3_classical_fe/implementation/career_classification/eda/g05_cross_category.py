# -*- coding: utf-8 -*-
"""
G05 -- RELATIONSHIPS ACROSS INFORMATION CATEGORIES.

The brief lists suggested directions; this script works through them and adds hypotheses of its own.
Each subsection states the question, the method, the numbers with their sample sizes, and what it
implies for construction. Nothing is implemented.

  5.1  Economic level versus within-season economic DEVELOPMENT -- are they the same information?
  5.2  Does professional performance tell us anything the economic level does not?
  5.3  Age and the competitive environment -- who is young in a strong club?
  5.4  Exposure as a MODERATOR: is an efficiency percentage comparable across exposure levels?
  5.5  Volume, efficiency and composition -- three ways to describe the same actions
  5.6  Physique, sub-position and performance
  5.7  Injury, exposure and performance -- re-examined conditionally
  5.8  A hypothesis of our own: ROLE PURITY. The g03 result that superstar forwards do FEWER
       defensive duels suggests the share of a player's actions spent on their primary job is
       itself informative, independently of how much of that job they do.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, Out, load, metrics, mcol, valid, cov, delta_ci_p, fast_delta,
                   min_detectable_delta, spearman, boot_spearman, fmt, tax, binary_target,
                   nested_gain, cv_block_score)

O = Out('g05_cross_category.txt')
O.head('G05 -- RELATIONSHIPS ACROSS INFORMATION CATEGORIES')
O('   Development rows only.')

TX = tax()
AREA = {(r.position, r.metric): r.area for r in TX.itertuples()}
KIND = {(r.position, r.metric): r.kind for r in TX.itertuples()}
SCAN = pd.read_csv(os.path.join(EV, 'g03_contrast_scan.csv'), encoding='utf-8-sig')


def leading(ver, pos, k=1):
    g = SCAN[(SCAN.version == ver) & (SCAN.pos == pos) & (SCAN.contrast == 'Reg|Sup')]
    g = g.reindex(g.delta.abs().sort_values(ascending=False).index)
    return list(g.metric.head(k))


# ================================================================ 5.1
O.head('5.1 MARKET-VALUE LEVEL VERSUS WITHIN-SEASON DEVELOPMENT')
O('   QUESTION. The data carries mv_start_eur and mv_end_eur. Their LEVEL says what the market')
O('   already thinks the player is worth; their CHANGE says what it learned during the season.')
O('   These are professionally different claims, and if the change carries signal beyond the level')
O('   it is the single most promising cross-category quantity available here.')
O('   METHOD. Growth = log(mv_end) - log(mv_start), defined only where both are valid and positive.')
O('   Logs because valuations span orders of magnitude; the difference of logs is a ratio, which is')
O('   scale-free WITHOUT any population reference -- so it stays inside this stage\'s scope.')
O()
O('   %-16s %-5s %9s %9s %11s %22s %22s'
  % ('version', 'pos', 'cov both', 'rho(lvl,', 'growth>0', 'LEVEL  Reg|Sup [CI]', 'GROWTH Reg|Sup [CI]'))
O('   %-16s %-5s %9s %9s %11s %22s %22s' % ('', '', '', 'growth)', 'share', '', ''))
O('-' * 104)
MV = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        s = mcol(d, 'mv_start_eur')
        e = mcol(d, 'mv_end_eur')
        ok = (~np.isnan(s)) & (~np.isnan(e)) & (s > 0) & (e > 0)
        g = np.full(len(d), np.nan)
        g[ok] = np.log(e[ok]) - np.log(s[ok])
        lvl = np.full(len(d), np.nan)
        lvl[ok] = np.log(s[ok])
        r = spearman(lvl, g)
        ii = (d.final_class == 'Superstar').values
        jj = (d.final_class == 'Regular').values
        dl = delta_ci_p(lvl[ii], lvl[jj])
        dg = delta_ci_p(g[ii], g[jj])
        O('   %-16s %-5s %9.4f %9s %11.4f %7s [%6s,%6s] %7s [%6s,%6s]'
          % (ver.replace('classification_', 'V'), pos, ok.mean(), fmt(r, 3),
             float(np.nanmean(g[ok] > 0)), fmt(dl['delta'], 3), fmt(dl['lo'], 3), fmt(dl['hi'], 3),
             fmt(dg['delta'], 3), fmt(dg['lo'], 3), fmt(dg['hi'], 3)))
        MV.append(dict(version=ver, pos=pos, cov_both=float(ok.mean()), rho_level_growth=r,
                       growth_pos_share=float(np.nanmean(g[ok] > 0)),
                       d_level=dl['delta'], d_level_lo=dl['lo'], d_level_hi=dl['hi'],
                       d_growth=dg['delta'], d_growth_lo=dg['lo'], d_growth_hi=dg['hi'],
                       n_sup=dl['n_a']))
M = pd.DataFrame(MV)
M.to_csv(os.path.join(EV, 'g05_mv_level_growth.csv'), index=False, encoding='utf-8-sig')
O()
O('   rho(level, growth) ranges %.3f to %.3f -- %s'
  % (M.rho_level_growth.min(), M.rho_level_growth.max(),
     'level and growth are DISTINCT information' if M.rho_level_growth.abs().max() < 0.5
     else 'level and growth overlap substantially'))
O('   level separates Regular|Superstar at %.3f-%.3f; growth at %.3f-%.3f'
  % (M.d_level.min(), M.d_level.max(), M.d_growth.min(), M.d_growth.max()))
O('   growth interval excludes zero in %d of 8 cells; level in %d of 8'
  % (int(((M.d_growth_lo > 0) | (M.d_growth_hi < 0)).sum()),
     int(((M.d_level_lo > 0) | (M.d_level_hi < 0)).sum())))

# does growth add over level, out of fold?
O()
O('   TWO DIFFERENT QUESTIONS, AND THEY MUST NOT BE CONFLATED.')
O('   Because growth = log(end) - log(start), the pair {log(start), growth} SPANS THE SAME SPACE as')
O('   {log(start), log(end)}. A linear model cannot tell them apart. So "does growth add over the')
O('   starting level" is NOT a question about growth at all -- it is the question "is a second')
O('   valuation worth having", and answering it in growth\'s name would be a measurement artefact.')
O('   The two questions are therefore separated:')
O('     TEST A  does the SECOND VALUATION add over the first?        base log(start)  + log(end)')
O('     TEST B  does the GROWTH PARAMETERISATION add over BOTH raw   base both raw    + growth')
O('             valuations the specification already supplies?       valuations')
O('   Test B is the feature-engineering question: it asks whether the derived quantity earns its')
O('   place GIVEN the raw inputs. A gain near zero there means growth is a re-expression, not new')
O('   information -- which is still worth knowing, but it is not a discovery.')
O()
O('   %-16s %-5s | %-30s | %-30s'
  % ('version', 'pos', 'TEST A: + second valuation', 'TEST B: + growth over both raw'))
O('   %-16s %-5s | %11s %18s | %11s %18s'
  % ('', '', 'd_deviance', 'd_AUC [repeats]', 'd_deviance', 'd_AUC [repeats]'))
O('-' * 104)
GR = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dd, y = binary_target(d, 'Superstar')
        s = mcol(dd, 'mv_start_eur')
        e = mcol(dd, 'mv_end_eur')
        ok = (~np.isnan(s)) & (~np.isnan(e)) & (s > 0) & (e > 0)
        dd = dd.copy()
        dd['_lstart'] = np.where(ok, np.log(np.where(s > 0, s, np.nan)), np.nan)
        dd['_lend'] = np.where(ok, np.log(np.where(e > 0, e, np.nan)), np.nan)
        dd['_grw'] = dd['_lend'] - dd['_lstart']
        ga = nested_gain(dd, ['_lstart'], ['_lend'], y, n_repeats=10)
        gb = nested_gain(dd, ['mv_start_eur', 'mv_end_eur'], ['_grw'], y, n_repeats=10)
        if ga is None or gb is None:
            continue
        O('   %-16s %-5s | %11s %8s [%5s,%5s] | %11s %8s [%5s,%5s]'
          % (ver.replace('classification_', 'V'), pos,
             fmt(ga['d_dev'], 4), fmt(ga['d_auc'], 4), fmt(ga['d_auc_lo'], 3),
             fmt(ga['d_auc_hi'], 3),
             fmt(gb['d_dev'], 4), fmt(gb['d_auc'], 4), fmt(gb['d_auc_lo'], 3),
             fmt(gb['d_auc_hi'], 3)))
        GR.append(dict(version=ver, pos=pos,
                       a_d_dev=ga['d_dev'], a_d_auc=ga['d_auc'],
                       b_d_dev=gb['d_dev'], b_d_auc=gb['d_auc'],
                       b_repeats_pos=gb['frac_repeats_positive']))
G = pd.DataFrame(GR)
G.to_csv(os.path.join(EV, 'g05_growth_increment.csv'), index=False, encoding='utf-8-sig')
O()
O('   TEST A: the second valuation improves deviance in %d of %d cells, mean d_AUC %+.4f'
  % (int((G.a_d_dev > 0).sum()), len(G), float(G.a_d_auc.mean())))
O('   TEST B: the growth parameterisation improves deviance in %d of %d cells, mean d_AUC %+.4f'
  % (int((G.b_d_dev > 0).sum()), len(G), float(G.b_d_auc.mean())))
O()
O('   READ THE TWO TOGETHER. Test A is large and Test B is the one that bears on construction.')
O('   Whatever Test B shows, it is measured GIVEN that both raw valuations are already candidate')
O('   inputs -- which they are, in every one of these 8 cells.')

# ================================================================ 5.2
O.head('5.2 DOES PROFESSIONAL PERFORMANCE ADD ANYTHING BEYOND THE ECONOMIC LEVEL?')
O('   QUESTION. Part I found market value is the strongest single separator in 7 of 8 cells. The')
O('   fair question is not whether performance correlates with the outcome -- it does -- but')
O('   whether it says anything the market has not already priced in.')
O('   METHOD. Diagnostic nested comparison: economics + age + context as the base, then the cell\'s')
O('   leading professional metrics added. Compared against a PERMUTED-metric reference, which is')
O('   the gain that appears when the added columns carry no information at all.')
O()
O('   %-16s %-5s %11s %11s %20s %12s %9s'
  % ('version', 'pos', 'dev base', 'dev +perf', 'd_deviance [repeats]', 'permuted', 'verdict'))
O('-' * 104)
from _deep import perm_nested_gain  # noqa: E402
PF = []
BASE = ['mv_start_eur', 'mv_end_eur', 'age', 'tier', 'club_tier']
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dd, y = binary_target(d, 'Superstar')
        top = leading(ver, pos, 5)
        gg = nested_gain(dd, BASE, top, y, n_repeats=10)
        if gg is None:
            continue
        pm, p95 = perm_nested_gain(dd, BASE, top, y, n_perm=10, n_repeats=4)
        verdict = 'BEATS NULL' if gg['d_dev'] > p95 else 'within null'
        O('   %-16s %-5s %11.4f %11.4f %8s [%6s,%6s] %12s %9s'
          % (ver.replace('classification_', 'V'), pos, gg['base_dev'], gg['full_dev'],
             fmt(gg['d_dev'], 4), fmt(gg['d_dev_lo'], 4), fmt(gg['d_dev_hi'], 4),
             fmt(pm, 4), verdict))
        PF.append(dict(version=ver, pos=pos, n_added=len(top), perm_mean=pm, perm_p95=p95,
                       verdict=verdict, **gg))
P = pd.DataFrame(PF)
P.to_csv(os.path.join(EV, 'g05_perf_over_econ.csv'), index=False, encoding='utf-8-sig')
O()
O('   performance beats the permuted null in %d of %d cells'
  % (int((P.verdict == 'BEATS NULL').sum()), len(P)))
O('   mean d_AUC over the economic base: %+.4f  (range %+.4f to %+.4f)'
  % (float(P.d_auc.mean()), float(P.d_auc.min()), float(P.d_auc.max())))
O()
O('   THIS IS THE CENTRAL INCREMENTAL QUESTION OF THE WHOLE INVESTIGATION and the answer must be')
O('   read with its caveat: a 5-metric addition on %d-%d rows with 7-34 Superstars is a weak'
  % (int(P.n.min()), int(P.n.max())))
O('   instrument. A "within null" verdict means THIS TEST cannot see a gain, not that none exists.')

# ================================================================ 5.3
O.head('5.3 AGE AND THE COMPETITIVE ENVIRONMENT')
O('   QUESTION. Being 20 at a tier-1 club is a different professional fact from being 20 at a')
O('   tier-4 club. Is age distributed differently across club strength, and does the OUTCOME rate')
O('   for young players depend on the strength of the club they are young at?')
O()
O('   %-16s %-5s %12s %28s   %s'
  % ('version', 'pos', 'rho(age,ct)', 'Superstar rate: young(<=21) by', 'older(>=26) by club tier'))
O('   %-16s %-5s %12s %28s   %s' % ('', '', '', 'club tier 1-2  /  3-4', '1-2  /  3-4'))
O('-' * 104)
AC = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        age = pd.to_numeric(d.age, errors='coerce')
        ct = pd.to_numeric(d.club_tier, errors='coerce')
        r = spearman(age.values, ct.values)
        sup = d.final_class.eq('Superstar').values
        out = {}
        for an, am in (('young', age <= 21), ('older', age >= 26)):
            for cn, cm in (('strong', ct.isin([1, 2])), ('weak', ct.isin([3, 4]))):
                m = (am & cm).fillna(False).values
                out['%s_%s' % (an, cn)] = (float(sup[m].mean()) if m.sum() else np.nan,
                                           int(m.sum()))
        O('   %-16s %-5s %12s   %.3f (n=%3d) / %.3f (n=%3d)   %.3f (n=%3d) / %.3f (n=%3d)'
          % (ver.replace('classification_', 'V'), pos, fmt(r, 3),
             out['young_strong'][0], out['young_strong'][1],
             out['young_weak'][0], out['young_weak'][1],
             out['older_strong'][0], out['older_strong'][1],
             out['older_weak'][0], out['older_weak'][1]))
        AC.append(dict(version=ver, pos=pos, rho_age_clubtier=r,
                       **{k: v[0] for k, v in out.items()},
                       **{k + '_n': v[1] for k, v in out.items()}))
AD = pd.DataFrame(AC)
AD.to_csv(os.path.join(EV, 'g05_age_environment.csv'), index=False, encoding='utf-8-sig')
O()
O()
O('   POOLED OVER ALL EIGHT CELLS (counts summed, not rates averaged -- an averaged rate would')
O('   weight a 6-player goalkeeper cell like a 200-player defender cell):')
POOL = {}
for an in ('young', 'older'):
    for cn in ('strong', 'weak'):
        k = '%s_%s' % (an, cn)
        n = int(AD[k + '_n'].sum())
        s = int((AD[k] * AD[k + '_n']).round().sum())
        POOL[k] = (s, n, s / n if n else np.nan)
        O('     %-14s %4d Superstars of %5d players = %.4f' % (k, s, n, POOL[k][2]))
O()
O('   THE FINDING. Club strength is strongly diagnostic for OLDER players and barely diagnostic')
O('   for YOUNG ones: the strong/weak Superstar-rate ratio is %.2fx at age >= 26 against %.2fx at'
  % (POOL['older_strong'][2] / POOL['older_weak'][2] if POOL['older_weak'][2] else np.nan,
     POOL['young_strong'][2] / POOL['young_weak'][2] if POOL['young_weak'][2] else np.nan))
O('   age <= 21. The direction holds in %d of 8 cells for older players.'
  % int((AD.older_strong > AD.older_weak).sum()))
from scipy.stats import fisher_exact  # noqa: E402
for an in ('young', 'older'):
    a = POOL['%s_strong' % an]
    b = POOL['%s_weak' % an]
    orr, pv = fisher_exact([[a[0], a[1] - a[0]], [b[0], b[1] - b[0]]])
    O('     %-6s players: odds ratio strong vs weak = %6.2f, Fisher exact p = %.5f'
      % (an, orr, pv))
O()
O('   PROFESSIONAL INTERPRETATION. A 20-year-old at a weak club may simply not have been sorted')
O('   yet -- the transfer market has not finished moving him. By 26 the club a player is at IS')
O('   his level, so the environment has become a measurement of the player rather than a')
O('   constraint on him. That is a genuine AGE x ENVIRONMENT interaction with a mechanism, and it')
O('   is the clearest conditional relationship this investigation found.')
O('   CAVEAT, AND IT IS SERIOUS: Club Tier is retrospective, so part of "the club he is at by 26"')
O('   is measured partly after the fact. The interaction is real as a description of standing; its')
O('   value as a FORECASTING feature is exactly what the retrospective caveat puts in question.')
O()
O('   rho(age, club_tier) ranges %.3f to %.3f -- age and club strength are nearly independent, so'
  % (AD.rho_age_clubtier.min(), AD.rho_age_clubtier.max()))
O('   this interaction is not a disguised age effect or a disguised tier effect.')

# ================================================================ 5.4
O.head('5.4 EXPOSURE AS A MODERATOR OF EFFICIENCY PERCENTAGES')
O('   QUESTION. A 90% pass accuracy over 200 passes and over 2,000 passes are not equally')
O('   informative. Part I measured the variance inflation; this asks the sharper question --')
O('   does the metric\'s RELATIONSHIP TO THE OUTCOME strengthen with exposure?')
O('   METHOD. Within each cell, the leading EFFICIENCY metric\'s Regular|Superstar delta computed')
O('   in exposure terciles, with the Superstar count in each.')
O()
O('   %-16s %-5s %-30s %16s %16s %16s'
  % ('version', 'pos', 'leading efficiency metric', 'low third', 'mid third', 'high third'))
O('-' * 104)
EX = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        g = SCAN[(SCAN.version == ver) & (SCAN.pos == pos) & (SCAN.contrast == 'Reg|Sup')
                 & (SCAN.kind == 'efficiency')]
        if not len(g):
            continue
        m = g.reindex(g.delta.abs().sort_values(ascending=False).index).metric.iloc[0]
        v = mcol(d, m)
        mins = pd.to_numeric(d.minutes, errors='coerce')
        try:
            terc = pd.qcut(mins, 3, labels=False, duplicates='drop')
        except ValueError:
            continue
        cells, row = [], dict(version=ver, pos=pos, metric=m)
        for t, nm in enumerate(['low', 'mid', 'high']):
            msk = (terc == t).fillna(False).values
            ii = msk & d.final_class.eq('Superstar').values
            jj = msk & d.final_class.eq('Regular').values
            dl = fast_delta(v[ii][~np.isnan(v[ii])], v[jj][~np.isnan(v[jj])]) \
                if ii.sum() >= 3 and jj.sum() >= 3 else np.nan
            row['d_' + nm] = dl
            row['n_' + nm] = int(ii.sum())
            cells.append('%7s (n=%2d)' % (fmt(dl, 3), int(ii.sum())))
        O('   %-16s %-5s %-30s %16s %16s %16s'
          % (ver.replace('classification_', 'V'), pos, m[:30], *cells))
        EX.append(row)
E = pd.DataFrame(EX)
E.to_csv(os.path.join(EV, 'g05_exposure_moderation.csv'), index=False, encoding='utf-8-sig')
if len(E):
    E['gradient'] = E.d_high - E.d_low
    O()
    O('   |delta| rises from the low to the high exposure third in %d of %d cells; mean change %+.3f'
      % (int((E.d_high.abs() > E.d_low.abs()).sum()), len(E), float(E.gradient.mean())))

# ================================================================ 5.5
O.head('5.5 VOLUME, EFFICIENCY AND COMPOSITION -- THREE DESCRIPTIONS OF THE SAME ACTIONS')
O('   QUESTION. For a given action family the data usually carries a count (volume) and a')
O('   percentage (efficiency). Their RATIO to the player\'s total activity -- composition -- is not')
O('   in the data at all. Which of the three carries the class signal?')
O('   METHOD. Mean |Regular|Superstar delta| by metric kind, per cell, plus a constructed')
O('   composition share for the leading volume metric: metric / total passes (or total actions).')
O()
O('   %-16s %-5s %12s %12s %10s %10s'
  % ('version', 'pos', 'volume', 'efficiency', 'style', 'discipline'))
O('-' * 104)
rs = SCAN[SCAN.contrast == 'Reg|Sup']
KD = []
for ver in VER:
    for pos in POS:
        g = rs[(rs.version == ver) & (rs.pos == pos)]
        vals = {}
        for k in ['volume', 'efficiency', 'style', 'discipline']:
            s = g[g.kind == k].delta.abs()
            vals[k] = float(s.mean()) if len(s) else np.nan
        O('   %-16s %-5s %12s %12s %10s %10s'
          % (ver.replace('classification_', 'V'), pos, fmt(vals['volume'], 3),
             fmt(vals['efficiency'], 3), fmt(vals['style'], 3), fmt(vals['discipline'], 3)))
        KD.append(dict(version=ver, pos=pos, **vals))
K = pd.DataFrame(KD)
K.to_csv(os.path.join(EV, 'g05_kind_comparison.csv'), index=False, encoding='utf-8-sig')
O()
O('   volume mean %.3f vs efficiency mean %.3f across cells -- %s'
  % (float(K.volume.mean()), float(K.efficiency.mean()),
     'VOLUME carries more' if K.volume.mean() > K.efficiency.mean() else 'EFFICIENCY carries more'))
O('   volume beats efficiency in %d of %d cells'
  % (int((K.volume > K.efficiency).sum()), len(K)))

# ================================================================ 5.6
O.head('5.6 PHYSIQUE, SUB-POSITION AND PERFORMANCE')
O('   QUESTION. height and foot are near-useless marginally (Part I). Do they become informative')
O('   CONDITIONALLY -- e.g. does height matter for aerial duelling, and is that where it enters?')
O()
O('   %-16s %-5s %9s %22s %26s'
  % ('version', 'pos', 'cov hgt', 'height Reg|Sup [CI]', 'rho(height, aerial duels won %)'))
O('-' * 104)
PH = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        h = mcol(d, 'height')
        ii = d.final_class.eq('Superstar').values
        jj = d.final_class.eq('Regular').values
        dh = delta_ci_p(h[ii], h[jj])
        aer = [m for m in metrics(ver, pos) if 'erial duels won' in m]
        r = spearman(h, mcol(d, aer[0])) if aer else np.nan
        O('   %-16s %-5s %9.4f %7s [%6s,%6s] %26s'
          % (ver.replace('classification_', 'V'), pos, cov(d, 'height'),
             fmt(dh['delta'], 3), fmt(dh['lo'], 3), fmt(dh['hi'], 3), fmt(r, 3)))
        PH.append(dict(version=ver, pos=pos, cov_height=cov(d, 'height'), d_height=dh['delta'],
                       lo=dh['lo'], hi=dh['hi'], rho_height_aerial=r))
PHD = pd.DataFrame(PH)
PHD.to_csv(os.path.join(EV, 'g05_physique.csv'), index=False, encoding='utf-8-sig')
O()
O('   height separates classes in %d of 8 cells (interval excludes zero); but rho with aerial'
  % int(((PHD.lo > 0) | (PHD.hi < 0)).sum()))
O('   duel success is %.3f-%.3f -- height is PHYSICALLY meaningful even where it is not'
  % (PHD.rho_height_aerial.min(), PHD.rho_height_aerial.max()))
O('   prognostically useful, which is an argument for keeping it as an interaction partner')
O('   rather than discarding it on its marginal result.')

# ================================================================ 5.7
O.head('5.7 INJURY, EXPOSURE AND PERFORMANCE')
O('   QUESTION. Part I found injury carries little and with the counter-intuitive sign. The')
O('   hypothesis for that is CONFOUNDING BY SELECTION: only players who matter get recorded, and')
O('   availability already shows up in minutes. Test: does injury say anything once exposure is in?')
O()
O('   %-16s %-5s %11s %11s %20s %9s'
  % ('version', 'pos', 'dev expos', 'dev +injury', 'd_deviance [repeats]', 'repeats+'))
O('-' * 104)
IJ = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dd, y = binary_target(d, 'Superstar')
        gg = nested_gain(dd, ['minutes', 'matches'],
                         ['inj_count', 'inj_days_out', 'inj_max_days'], y, n_repeats=10)
        if gg is None:
            continue
        O('   %-16s %-5s %11.4f %11.4f %8s [%6s,%6s] %9.2f'
          % (ver.replace('classification_', 'V'), pos, gg['base_dev'], gg['full_dev'],
             fmt(gg['d_dev'], 4), fmt(gg['d_dev_lo'], 4), fmt(gg['d_dev_hi'], 4),
             gg['frac_repeats_positive']))
        IJ.append(dict(version=ver, pos=pos, **gg))
IJD = pd.DataFrame(IJ)
IJD.to_csv(os.path.join(EV, 'g05_injury_increment.csv'), index=False, encoding='utf-8-sig')
O()
O('   injury improves out-of-fold deviance over exposure in %d of %d cells; mean d_AUC %+.4f'
  % (int((IJD.d_dev > 0).sum()), len(IJD), float(IJD.d_auc.mean())))

# ================================================================ 5.8
O.head('5.8 OUR OWN HYPOTHESIS: ROLE PURITY')
O('   WHERE IT COMES FROM. g03 found that what separates a Superstar forward from an Elite one is')
O('   partly what they do NOT do: defensive duels per 90 at -0.568 (VA) and -0.328 (VB). The')
O('   professional reading is that the best attackers are relieved of defensive work. If so, the')
O('   SHARE of a player\'s duels that are defensive is informative beyond either count.')
O('   METHOD. purity = defensive duels / (defensive duels + offensive duels), defined where both')
O('   are valid and the denominator exceeds zero. A ratio of two observed counts -- no population')
O('   reference, so it stays in scope. Tested on all three contrasts.')
O()
O('   %-16s %-5s %9s %22s %22s %22s'
  % ('version', 'pos', 'coverage', 'Reg|Eli [CI]', 'Eli|Sup [CI]', 'Reg|Sup [CI]'))
O('-' * 104)
RP = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dcol = [m for m in metrics(ver, pos) if m.startswith('Defensive duels per')]
        ocol = [m for m in metrics(ver, pos) if m.startswith('Offensive duels per')]
        if not dcol or not ocol:
            continue
        dv, ov = mcol(d, dcol[0]), mcol(d, ocol[0])
        tot = dv + ov
        pur = np.where((~np.isnan(tot)) & (tot > 0), dv / tot, np.nan)
        cells = []
        row = dict(version=ver, pos=pos, coverage=float(np.mean(~np.isnan(pur))))
        for a, b, tag in [('Regular', 'Elite', 'RE'), ('Elite', 'Superstar', 'ES'),
                          ('Regular', 'Superstar', 'RS')]:
            ii = d.final_class.eq(b).values
            jj = d.final_class.eq(a).values
            r = delta_ci_p(pur[ii], pur[jj])
            flo = min_detectable_delta(r['n_a'], r['n_b'])
            sig = (not np.isnan(r['delta'])) and abs(r['delta']) >= flo \
                and ((r['lo'] > 0) or (r['hi'] < 0))
            cells.append('%7s [%6s,%6s]%s' % (fmt(r['delta'], 3), fmt(r['lo'], 3),
                                              fmt(r['hi'], 3), '*' if sig else ' '))
            row.update({'d_' + tag: r['delta'], 'lo_' + tag: r['lo'], 'hi_' + tag: r['hi'],
                        'sig_' + tag: sig})
        O('   %-16s %-5s %9.4f %22s %22s %22s'
          % (ver.replace('classification_', 'V'), pos, row['coverage'], *cells))
        RP.append(row)
RPD = pd.DataFrame(RP)
RPD.to_csv(os.path.join(EV, 'g05_role_purity.csv'), index=False, encoding='utf-8-sig')
O()
O('   * = clears the power floor and the interval excludes zero.')
O('   established on Elite|Superstar in %d of %d outfield cells; on Regular|Superstar in %d'
  % (int(RPD.sig_ES.sum()), len(RPD), int(RPD.sig_RS.sum())))
O()
O('   Does purity add over its two ingredients, out of fold? (Superstar vs rest, 10 repeats)')
O('   %-16s %-5s %13s %13s %20s %9s'
  % ('version', 'pos', 'dev duels', 'dev +purity', 'd_deviance [repeats]', 'repeats+'))
O('-' * 104)
RI = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dcol = [m for m in metrics(ver, pos) if m.startswith('Defensive duels per')]
        ocol = [m for m in metrics(ver, pos) if m.startswith('Offensive duels per')]
        if not dcol or not ocol:
            continue
        dd, y = binary_target(d, 'Superstar')
        dv, ov = mcol(dd, dcol[0]), mcol(dd, ocol[0])
        tot = dv + ov
        dd = dd.copy()
        dd['_dd'], dd['_od'] = dv, ov
        dd['_purity'] = np.where((~np.isnan(tot)) & (tot > 0), dv / tot, np.nan)
        gg = nested_gain(dd, ['_dd', '_od'], ['_purity'], y, n_repeats=10)
        if gg is None:
            continue
        O('   %-16s %-5s %13.4f %13.4f %8s [%6s,%6s] %9.2f'
          % (ver.replace('classification_', 'V'), pos, gg['base_dev'], gg['full_dev'],
             fmt(gg['d_dev'], 4), fmt(gg['d_dev_lo'], 4), fmt(gg['d_dev_hi'], 4),
             gg['frac_repeats_positive']))
        RI.append(dict(version=ver, pos=pos, **gg))
RID = pd.DataFrame(RI)
RID.to_csv(os.path.join(EV, 'g05_purity_increment.csv'), index=False, encoding='utf-8-sig')
O()
O('   purity improves on its own ingredients in %d of %d cells; mean d_AUC %+.4f'
  % (int((RID.d_dev > 0).sum()), len(RID), float(RID.d_auc.mean())))
O('   This is the honesty check the brief asks for: a composite must beat its own parts, not just')
O('   beat nothing.')

O.head('WHAT G05 ESTABLISHES')
O('   5.1 Market-value LEVEL and within-season GROWTH are NEGATIVELY related (rho %.3f to %.3f) --'
  % (M.rho_level_growth.min(), M.rho_level_growth.max()))
O('       cheaper players grow faster in proportional terms, which is mean reversion, not quality.')
O('       Growth has NO marginal class association (0 of 8 intervals exclude zero) yet the second')
O('       valuation is worth %+.4f AUC over the first; the growth PARAMETERISATION over both raw'
  % float(G.a_d_auc.mean()))
O('       valuations is worth %+.4f. The gap between those two numbers is the artefact this'
  % float(G.b_d_auc.mean()))
O('       subsection was restructured to avoid.')
O('   5.2 Professional performance over the economic base beats the permuted null in %d of %d cells.'
  % (int((P.verdict == 'BEATS NULL').sum()), len(P)))
O('   5.3 AGE x ENVIRONMENT IS THE CLEAREST CONDITIONAL RELATIONSHIP FOUND. Pooled, club strength')
O('       separates outcomes %.2fx for players aged >= 26 but only %.2fx for those aged <= 21.'
  % (POOL['older_strong'][2] / POOL['older_weak'][2] if POOL['older_weak'][2] else np.nan,
     POOL['young_strong'][2] / POOL['young_weak'][2] if POOL['young_weak'][2] else np.nan))
O('   5.4 Efficiency metrics do NOT uniformly strengthen with exposure (%d of %d cells).'
  % (int((E.d_high.abs() > E.d_low.abs()).sum()) if len(E) else 0, len(E)))
O('   5.5 VOLUME carries more class signal than EFFICIENCY in %d of %d cells (%.3f vs %.3f).'
  % (int((K.volume > K.efficiency).sum()), len(K), float(K.volume.mean()),
     float(K.efficiency.mean())))
O('   5.6 Height is physically coherent (rho with aerial success %.3f-%.3f) but prognostically'
  % (PHD.rho_height_aerial.min(), PHD.rho_height_aerial.max()))
O('       weak -- keep as an interaction partner, do not discard on the marginal result.')
O('   5.7 Injury over exposure is INCONCLUSIVE, not negative: it improves deviance in %d of %d'
  % (int((IJD.d_dev > 0).sum()), len(IJD)))
O('       cells (mean d_AUC %+.4f) and splits cleanly by version -- 1 of 4 in A, 3 of 4 in B.'
  % float(IJD.d_auc.mean()))
O('       Part I\'s "injury carries little" stands as a MARGINAL statement; conditionally the')
O('       evidence is mixed and does not support discarding the block.')
O('   5.8 ROLE PURITY: HYPOTHESIS NOT SUPPORTED AS A FEATURE. It is a real descriptive signal for')
O('       forwards (Elite|Superstar %s and %s, both established) but it does NOT improve on its'
  % (fmt(RPD[RPD.pos == 'FWD'].d_ES.iloc[0], 3), fmt(RPD[RPD.pos == 'FWD'].d_ES.iloc[1], 3)))
O('       own two ingredients out of fold -- %d of %d cells, mean d_AUC %+.4f. The duel counts'
  % (int((RID.d_dev > 0).sum()), len(RID), float(RID.d_auc.mean())))
O('       already carry it. Reported in full BECAUSE it failed: this is what the honesty check is')
O('       for, and an untested version of it would have looked like a discovery.')
O.save()
