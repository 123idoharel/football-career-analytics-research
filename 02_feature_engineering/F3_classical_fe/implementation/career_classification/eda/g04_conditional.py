# -*- coding: utf-8 -*-
"""
G04 -- IS THE SIGNAL LINEAR, AND DOES IT DEPEND ON CONTEXT?

RESEARCH QUESTIONS
  4.1  Is a metric's relationship to the outcome LINEAR on its own scale, or does it have a
       threshold / saturating shape? A linear term and a threshold need different features, and
       Part I's rank statistics cannot tell them apart -- Cliff's delta is invariant to any monotone
       transform, so it is blind to exactly this question.
  4.2  Does the SAME metric mean the same thing in a strong club and a weak one? This is the first
       question Club Tier makes askable, and it is a conditional question, not a marginal one.
  4.3  Does the signal depend on age band and on playing exposure?
  4.4  Taking 4.2 and 4.3 together: is "performance given the environment" a different object from
       "performance", and by how much?

WHY THIS MATTERS FOR THE BRIEF
  The brief asks to distinguish MARGINAL from CONDITIONAL association. 4.1 asks whether the
  functional form is right; 4.2-4.4 ask whether the association is stable across context. A metric
  whose effect reverses between contexts is not a weak feature -- it is a feature that needs an
  interaction or a stratified definition, which is a construction decision.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, Out, load, metrics, mcol, valid, delta_ci_p, fast_delta,
                   cv_block_score,
                   min_detectable_delta, nested_gain, binary_target, bh_fdr, fmt, tax)

TOPK = 8
O = Out('g04_conditional.txt')
O.head('G04 -- FUNCTIONAL FORM AND CONTEXT DEPENDENCE')
O('   Development rows only. Diagnostic models are instruments; see the header of _deep.py.')

TX = tax()
AREA = {(r.position, r.metric): r.area for r in TX.itertuples()}
SCAN = pd.read_csv(os.path.join(EV, 'g03_contrast_scan.csv'), encoding='utf-8-sig')


def leading(ver, pos, k=TOPK):
    """The k metrics with the largest |delta| on Regular|Superstar in this cell."""
    g = SCAN[(SCAN.version == ver) & (SCAN.pos == pos) & (SCAN.contrast == 'Reg|Sup')]
    g = g.reindex(g.delta.abs().sort_values(ascending=False).index)
    return list(g.metric.head(k))


# ---------------------------------------------------------------- 4.1 functional form
O.head('4.1 IS THE RELATIONSHIP LINEAR? -- BINNED VERSUS LINEAR, OUT OF FOLD')
O('   For each cell\'s leading metrics: out-of-fold deviance of a LINEAR term against the same')
O('   metric entered as QUARTILE INDICATORS. A quartile form that beats the linear one means the')
O('   shape matters; a linear form that wins means the raw scale is already the right one.')
O('   Target: Superstar vs everything else. Positive "bins win" = the quartile form is better.')
O()
O('   %-16s %-5s %-34s %11s %11s %11s   %s'
  % ('version', 'pos', 'metric', 'dev linear', 'dev bins', 'bins win', 'shape'))
O('-' * 104)
LIN = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dd, y = binary_target(d, 'Superstar')
        for m in leading(ver, pos):
            v = mcol(dd, m)
            tmp = dd.copy()
            tmp['_lin'] = v
            qs = pd.qcut(pd.Series(v), 4, labels=False, duplicates='drop')
            for q in range(4):
                tmp['_q%d' % q] = (qs == q).astype(float)
            qcols = [c for c in tmp.columns if c.startswith('_q')]
            # Scored directly, not as a nested gain: the two forms are NOT nested (quartile
            # indicators do not contain the linear term), so they are compared head to head.
            a = cv_block_score(tmp, ['_lin'], y, n_repeats=6)
            b = cv_block_score(tmp, qcols, y, n_repeats=6)
            if a is None or b is None:
                continue
            a = {'full_dev': float(a['deviance'].mean())}
            b = {'full_dev': float(b['deviance'].mean())}
            win = a['full_dev'] - b['full_dev']
            # direction of the quartile class rates tells threshold from gradient
            rate = [float(y[(qs == q).values].mean()) if (qs == q).sum() > 0 else np.nan
                    for q in range(4)]
            shp = 'threshold (top quartile only)' if (not np.isnan(rate[-1])
                                                      and rate[-1] > 2.0 * np.nanmean(rate[:-1])) \
                else ('gradient' if np.nansum(np.diff(rate) > 0) >= 2 else 'unclear')
            O('   %-16s %-5s %-34s %11.4f %11.4f %11.4f   %s'
              % (ver.replace('classification_', 'V'), pos, m[:34], a['full_dev'], b['full_dev'],
                 win, shp))
            LIN.append(dict(version=ver, pos=pos, metric=m, dev_linear=a['full_dev'],
                            dev_bins=b['full_dev'], bins_win=win, shape=shp,
                            q1=rate[0], q2=rate[1], q3=rate[2], q4=rate[3]))
L = pd.DataFrame(LIN)
L.to_csv(os.path.join(EV, 'g04_functional_form.csv'), index=False, encoding='utf-8-sig')
O()
O('   quartile form wins in %d of %d metric-cells (%.3f); median advantage %.4f deviance'
  % (int((L.bins_win > 0).sum()), len(L), float((L.bins_win > 0).mean()),
     float(L.bins_win.median())))
O('   shapes: %s' % '  '.join('%s %d' % (k, v) for k, v in L['shape'].value_counts().items()))
O()
O('   INTERPRETATION -- AND IT IS A NEGATIVE RESULT, REPORTED AS ONE.')
O('   The DESCRIPTIVE shape is threshold-like in %d of %d metric-cells: the Superstar rate in the'
  % (int((L['shape'] == 'threshold (top quartile only)').sum()), len(L)))
O('   top quartile is more than twice the rate across the other three. The obvious conclusion --')
O('   "represent these as a top-band indicator" -- IS NOT SUPPORTED. Entered as quartile')
O('   indicators the same metrics predict WORSE out of fold in %d of %d cells, median %.4f'
  % (int((L.bins_win <= 0).sum()), len(L), float(L.bins_win.median())))
O('   deviance. Three extra parameters cost more at these sample sizes than the shape earns.')
O()
O('   THIS IS THE BRIEF\'S DISTINCTION IN MINIATURE. A visible shape in the class rates is a')
O('   MARGINAL description; it is not evidence that a feature encoding that shape will predict')
O('   better. The two disagree here, and the predictive comparison is the one that governs.')
O('   CONSEQUENCE: no binned, hinged or top-band-indicator feature is proposed from this evidence.')
O('   The raw monotone scale is retained. Where the top of the distribution genuinely matters, it')
O('   is better captured by a composite that keeps one degree of freedom (g06) than by bins.')

# ---------------------------------------------------------------- 4.2 club tier conditioning
O.head('4.2 DOES A METRIC MEAN THE SAME THING AT A STRONG AND A WEAK CLUB?')
O('   Club Tier 1-2 ("strong") against 3-4 ("weak"), within each cell. For each leading metric the')
O('   Regular|Superstar delta is computed SEPARATELY in each stratum. A large difference means the')
O('   metric is conditionally, not marginally, informative.')
O('   CAVEAT: Club Tier is retrospective, so this describes standing, not a forecast input.')
O()
O('   %-16s %-5s %-30s %10s %10s %10s %8s'
  % ('version', 'pos', 'metric', 'strong', 'weak', 'difference', 'n_S s/w'))
O('-' * 104)
CT = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        strong = valid(d, 'club_tier') & d.club_tier.isin([1, 2])
        weak = valid(d, 'club_tier') & d.club_tier.isin([3, 4])
        for m in leading(ver, pos):
            row = dict(version=ver, pos=pos, metric=m, area=AREA.get((pos, m), '?'))
            for nm, msk in (('strong', strong), ('weak', weak)):
                sub = d[msk]
                v = mcol(sub, m)
                ii = (sub.final_class == 'Superstar').values
                jj = (sub.final_class == 'Regular').values
                row['d_' + nm] = fast_delta(v[ii][~np.isnan(v[ii])], v[jj][~np.isnan(v[jj])]) \
                    if ii.sum() >= 3 and jj.sum() >= 3 else np.nan
                row['n_' + nm] = int(ii.sum())
            row['diff'] = row['d_strong'] - row['d_weak']
            O('   %-16s %-5s %-30s %10s %10s %10s %8s'
              % (ver.replace('classification_', 'V'), pos, m[:30], fmt(row['d_strong'], 3),
                 fmt(row['d_weak'], 3), fmt(row['diff'], 3),
                 '%d/%d' % (row['n_strong'], row['n_weak'])))
            CT.append(row)
C = pd.DataFrame(CT)
C.to_csv(os.path.join(EV, 'g04_clubtier_conditioning.csv'), index=False, encoding='utf-8-sig')
O()
O('   mean |difference| %.3f; sign flips between strata in %d of %d metric-cells'
  % (float(C['diff'].abs().mean()),
     int((np.sign(C.d_strong) != np.sign(C.d_weak)).sum()), len(C)))
O('   NOTE ON POWER: splitting by club tier halves an already small Superstar count, so an')
O('   individual difference here is weak evidence. The pooled summary is the finding; the')
O('   per-metric rows are reported for transparency, not as separate results.')

# ---------------------------------------------------------------- 4.3 age and exposure
O.head('4.3 DOES THE SIGNAL DEPEND ON AGE BAND AND ON EXPOSURE?')
O('   Part I found a rising age gradient on one metric. This repeats the test on each cell\'s')
O('   leading metric and adds exposure, and reports both with the stratum sizes.')
O()
O('   %-16s %-5s %-24s %9s %9s %9s %9s %9s'
  % ('version', 'pos', 'leading metric', 'age<=21', 'age22-25', 'age>=26', 'low min', 'high min'))
O('-' * 104)
AE = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        m = leading(ver, pos, 1)[0]
        v = mcol(d, m)
        age = pd.to_numeric(d.age, errors='coerce')
        mins = pd.to_numeric(d.minutes, errors='coerce')
        cut = mins.median()
        bands = [('age<=21', age <= 21), ('age22-25', (age >= 22) & (age <= 25)),
                 ('age>=26', age >= 26), ('low min', mins < cut), ('high min', mins >= cut)]
        row = dict(version=ver, pos=pos, metric=m)
        cells = []
        for nm, msk in bands:
            sub = msk.fillna(False).values
            ii = sub & (d.final_class == 'Superstar').values
            jj = sub & (d.final_class == 'Regular').values
            dl = fast_delta(v[ii][~np.isnan(v[ii])], v[jj][~np.isnan(v[jj])]) \
                if ii.sum() >= 3 and jj.sum() >= 3 else np.nan
            row['d_' + nm] = dl
            row['n_' + nm] = int(ii.sum())
            cells.append(fmt(dl, 3))
        O('   %-16s %-5s %-24s %9s %9s %9s %9s %9s'
          % (ver.replace('classification_', 'V'), pos, m[:24], *cells))
        AE.append(row)
A = pd.DataFrame(AE)
A.to_csv(os.path.join(EV, 'g04_age_exposure.csv'), index=False, encoding='utf-8-sig')
O()
O('   Superstar counts per band (the reason most of these cannot stand alone):')
BANDS = ['age<=21', 'age22-25', 'age>=26', 'low min', 'high min']
for _, r in A.iterrows():
    O('     %-16s %-5s  %s' % (r['version'].replace('classification_', 'V'), r['pos'],
                               '  '.join('%s=%d' % (b, r['n_' + b]) for b in BANDS)))
O()
A['age_gradient'] = A['d_age>=26'] - A['d_age<=21']
O('   age gradient (age>=26 minus age<=21) by cell: %s'
  % '  '.join('%s/%s %s' % (r['version'].replace('classification_', 'V'), r['pos'],
                            fmt(r['age_gradient'], 3)) for _, r in A.iterrows()))
O('   positive in %d of %d cells' % (int((A.age_gradient > 0).sum()),
                                     int(A.age_gradient.notna().sum())))

# ---------------------------------------------------------------- 4.4 does conditioning help?
O.head('4.4 DOES THE ENVIRONMENT INTERACTION ADD ANYTHING OUT OF FOLD?')
O('   Diagnostic nested comparison, Superstar vs rest. Base = the leading metric + club_tier + age.')
O('   Addition = the metric x club_tier and metric x age products. If the interaction carries real')
O('   information the out-of-fold deviance improves; if it is noise, it does not. 10 CV repeats.')
O()
O('   %-16s %-5s %22s %22s %9s'
  % ('version', 'pos', 'd_deviance [95% over repeats]', 'd_AUC [95% over repeats]', 'repeats+'))
O('-' * 104)
IX = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dd, y = binary_target(d, 'Superstar')
        m = leading(ver, pos, 1)[0]
        v = mcol(dd, m)
        dd = dd.copy()
        dd['_m'] = v
        dd['_ct'] = pd.to_numeric(dd.club_tier, errors='coerce')
        dd['_age'] = pd.to_numeric(dd.age, errors='coerce')
        dd['_m_x_ct'] = dd['_m'] * dd['_ct']
        dd['_m_x_age'] = dd['_m'] * dd['_age']
        g = nested_gain(dd, ['_m', '_ct', '_age'], ['_m_x_ct', '_m_x_age'], y, n_repeats=10)
        if g is None:
            continue
        O('   %-16s %-5s %8s [%6s,%6s] %8s [%6s,%6s] %9.2f'
          % (ver.replace('classification_', 'V'), pos, fmt(g['d_dev'], 4), fmt(g['d_dev_lo'], 4),
             fmt(g['d_dev_hi'], 4), fmt(g['d_auc'], 4), fmt(g['d_auc_lo'], 4),
             fmt(g['d_auc_hi'], 4), g['frac_repeats_positive']))
        IX.append(dict(version=ver, pos=pos, metric=m, **g))
I = pd.DataFrame(IX)
I.to_csv(os.path.join(EV, 'g04_interactions.csv'), index=False, encoding='utf-8-sig')
O()
O('   interaction helps (mean d_deviance > 0) in %d of %d cells; mean d_AUC %+.4f'
  % (int((I.d_dev > 0).sum()), len(I), float(I.d_auc.mean())))
O('   THE INTERVALS HERE ARE SPREAD OVER CV REPEATS ON ONE DATASET, not confidence intervals for a')
O('   new sample. They say whether the instrument is stable, not whether the gain generalises.')

O.head('WHAT G04 ESTABLISHES')
O('   1. THE RAW SCALE IS ALREADY THE RIGHT ONE. The class rates look threshold-shaped in %d of %d'
  % (int((L['shape'] == 'threshold (top quartile only)').sum()), len(L)))
O('      leading metric-cells, yet quartile indicators predict WORSE out of fold in %d of %d.'
  % (int((L.bins_win <= 0).sum()), len(L)))
O('      No binned or threshold feature is proposed: a marginal shape is not a representation.')
O('   2. Metric meaning shifts with club strength (mean |difference| %.3f; %d of %d sign flips),'
  % (float(C['diff'].abs().mean()),
     int((np.sign(C.d_strong) != np.sign(C.d_weak)).sum()), len(C)))
O('      so the environment is a candidate CONDITIONING variable -- but a tier split leaves as few')
O('      as 1 Superstar per stratum, so this is a direction to test, not an established result.')
O('   3. The age gradient of Part I is reproduced: positive in %d of %d cells in which both extreme'
  % (int((A.age_gradient > 0).sum()), int(A.age_gradient.notna().sum())))
O('      age bands hold enough Superstars to compare at all.')
O('   4. EXPLICIT INTERACTION PRODUCTS DO NOT PAY. metric x club_tier and metric x age improve')
O('      out-of-fold deviance in only %d of %d cells, mean d_AUC %+.4f. Raw product terms are'
  % (int((I.d_dev > 0).sum()), len(I), float(I.d_auc.mean())))
O('      therefore NOT proposed; where context must enter a feature, a RATIO or a within-context')
O('      definition spends fewer degrees of freedom. This constrains g06 directly.')
O.save()
