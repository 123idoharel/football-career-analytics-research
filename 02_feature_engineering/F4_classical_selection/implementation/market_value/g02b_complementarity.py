# -*- coding: utf-8 -*-
"""
g02b -- is the correlation ratio genuinely complementary to Spearman, or just a noisier copy?

Three tests, because "complementary" is a claim that can be checked:

  1.  AGREEMENT.  How closely the two measures rank the candidate variables.  If the rank
      correlation between them is near one, the second measure adds ordering, not information.

  2.  DISAGREEMENT AT THE THRESHOLD.  How many variables each measure admits that the other
      rejects, at each threshold under consideration.  This is the quantity that actually
      changes a feature set.

  3.  WHETHER THE DISAGREEMENT IS REAL.  For every variable the correlation ratio admits and
      Spearman rejects, measure the CURVATURE -- the extra variance a quadratic in the ranked
      feature explains over a linear term.  A genuine non-monotone relationship shows curvature;
      a bias or binning artefact does not.  Without this test the complementarity claim rests on
      the measure disagreeing with itself.

A calibration check is included: on a synthetic linear relation the two measures must agree, and
on a synthetic U-shape the correlation ratio must see what Spearman cannot.  If that fails the
implementation is wrong and nothing below means anything.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.dirname(HERE)
FINAL = os.path.dirname(SEL)
MV = os.path.dirname(FINAL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FINAL, 'scripts'))
sys.path.insert(0, os.path.join(MV, 'eda', 'scripts'))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M
from g00_stats import eta_corrected, feature_groups

EVID = os.path.join(SEL, 'evidence')
MEAS = pd.read_csv(os.path.join(EVID, 'g01_measures.csv'))
THRESHOLDS = [0.100, 0.085, 0.070, 0.050]

L = []


def say(t=''):
    print(t)
    L.append(t)


say('g02b -- complementarity of the two relevance measures')
say('=' * 96)
say('')

# ---------------------------------------------------------------------------------------------
say('0  CALIBRATION -- the implementation, on relations whose answer is known')
say('')
rng = np.random.default_rng(20261223)
x = rng.normal(size=20000)
cal = []
for name, y in (('linear, |rho| ~ 0.29', 0.3 * x + rng.normal(size=20000)),
                ('linear, |rho| ~ 0.08', 0.08 * x + rng.normal(size=20000)),
                ('pure U-shape', x ** 2 + rng.normal(size=20000)),
                ('independent', rng.normal(size=20000))):
    e = eta_corrected(feature_groups(x, False), y)[0]
    r = abs(M.spearman(x, y))
    cal.append(dict(relation=name, abs_rho=r, eta=e, difference=e - r))
CAL = pd.DataFrame(cal)
say(CAL.to_string(index=False, float_format=lambda v: '%.4f' % v))
say('')
ok_lin = abs(CAL.difference.iloc[0]) < 0.06 and abs(CAL.difference.iloc[1]) < 0.06
ok_u = CAL.eta.iloc[2] > 0.4 and CAL.abs_rho.iloc[2] < 0.05
ok_ind = CAL.eta.iloc[3] < 0.03
say('  linear agreement: %s | U-shape detected: %s | independence reads near zero: %s'
    % (ok_lin, ok_u, ok_ind))
say('  The bias correction matters here: at ten bins and n = 20,000 the UNCORRECTED ratio under')
say('  independence is sqrt((k-1)/(n-1)) = %.4f, which is already an appreciable fraction of the'
    % np.sqrt(9.0 / 19999.0))
say('  0.050 threshold; the corrected statistic reads %.4f instead.' % CAL.eta.iloc[3])
say('')

# ---------------------------------------------------------------------------------------------
say('1  AGREEMENT across the real candidate variables')
say('')
num = MEAS[~MEAS.is_categorical].dropna(subset=['abs_rho', 'eta'])
say('  %d numeric (dataset, variable, horizon) cells.' % len(num))
say('  Spearman between |rho| and eta across cells: %.4f' % M.spearman(num.abs_rho.to_numpy(),
                                                                      num.eta.to_numpy()))
say('  Pearson  between |rho| and eta across cells: %.4f' % M.pearson(num.abs_rho.to_numpy(),
                                                                     num.eta.to_numpy()))
say('  eta exceeds |rho| in %.1f%% of cells; median eta - |rho| = %+.4f'
    % (100.0 * (num.eta > num.abs_rho).mean(), float((num.eta - num.abs_rho).median())))
say('')
say('  by block (median of each measure):')
say(num.groupby('block')[['abs_rho', 'eta', 'dcor', 'abs_partial']].median()
    .to_string(float_format=lambda v: '%.4f' % v))
say('')

# ---------------------------------------------------------------------------------------------
say('2  DISAGREEMENT AT THE THRESHOLD (per-variable, pass at any horizon)')
say('')
PV = MEAS.groupby(['setting', 'pos', 'variable', 'is_categorical']).agg(
    abs_rho=('abs_rho', 'max'), eta=('eta', 'max'), dcor=('dcor', 'max'),
    abs_partial=('abs_partial', 'max')).reset_index()
rows = []
for t in THRESHOLDS:
    r_ok = PV.abs_rho >= t
    e_ok = PV.eta >= t
    rows.append(dict(threshold=t,
                     variables=len(PV),
                     rho_only=int((r_ok & ~e_ok).sum()),
                     eta_only=int((e_ok & ~r_ok).sum()),
                     both=int((r_ok & e_ok).sum()),
                     neither=int((~r_ok & ~e_ok).sum()),
                     either_total=int((r_ok | e_ok).sum()),
                     both_total=int((r_ok & e_ok).sum())))
D = pd.DataFrame(rows)
say(D.to_string(index=False))
say('')
say('  `eta_only` is what the second measure ADDS; `rho_only` is what it would lose if it')
say('  replaced Spearman. Both numbers matter and they are not symmetric.')
say('')

# ---------------------------------------------------------------------------------------------
say('3  IS THE DISAGREEMENT REAL?  Curvature of the variables the ratio admits alone')
say('')
t0 = 0.070
only = PV[(PV.eta >= t0) & (PV.abs_rho < t0) & (~PV.is_categorical)]
base = PV[(PV.abs_rho >= t0) & (~PV.is_categorical)]
curv = []
cache = {}
#  the reference group is sampled ACROSS the eight datasets: `head()` would draw it almost
#  entirely from one of them, and curvature is not comparable across positions.
ref = (base.sample(n=min(160, len(base)), random_state=20261223)
       if len(base) > 160 else base)
for tag, sub, lbl in (('eta_only', only, 'admitted by the ratio alone'),
                      ('rho_pass', ref, 'admitted by Spearman (reference)')):
    for _, r in sub.sort_values(['setting', 'pos']).iterrows():
        key = (r.setting, r['pos'])
        if key not in cache:
            cache.clear()
            d = pd.read_parquet(os.path.join(S.DATA, 'mv_%s_%s.parquet' % (r['pos'], r.setting)))
            cache[key] = d[d.split == 'development'].reset_index(drop=True)
        d = cache[key]
        if r.variable not in d.columns:
            continue
        v = pd.to_numeric(d[r.variable], errors='coerce').to_numpy(float)
        y = d['y_1'].to_numpy(float)
        m = np.isfinite(v) & np.isfinite(y)
        if m.sum() < 200:
            continue
        curv.append(dict(kind=tag, label=lbl, setting=r.setting, pos=r['pos'],
                         variable=r.variable, abs_rho=r.abs_rho, eta=r.eta,
                         curvature=M.curvature(v[m], y[m])))
CV = pd.DataFrame(curv)
CV.to_csv(os.path.join(EVID, 'g02b_curvature.csv'), index=False, encoding='utf-8')
if len(CV):
    say(CV.groupby(['kind', 'label']).curvature.describe(
        percentiles=[0.5, 0.9]).to_string(float_format=lambda v: '%.5f' % v))
    say('')
    a = CV[CV.kind == 'eta_only'].curvature.dropna()
    b = CV[CV.kind == 'rho_pass'].curvature.dropna()
    if len(a) and len(b):
        say('  median curvature: ratio-only %.5f vs Spearman-admitted %.5f  (ratio %.2fx)'
            % (a.median(), b.median(), a.median() / b.median() if b.median() else np.nan))
        say('  share with curvature above 0.001: ratio-only %.1f%%, Spearman-admitted %.1f%%'
            % (100.0 * (a > 0.001).mean(), 100.0 * (b > 0.001).mean()))
    say('')
    say('  The variables the ratio admits alone, ordered by what it sees:')
    say(CV[CV.kind == 'eta_only'].sort_values('eta', ascending=False)[
        ['setting', 'pos', 'variable', 'abs_rho', 'eta', 'curvature']].head(20)
        .to_string(index=False, float_format=lambda v: '%.4f' % v))
say('')

# ---------------------------------------------------------------------------------------------
say('4  THE UNORDERED CATEGORICALS')
say('')
cat = PV[PV.is_categorical]
say('  %d (dataset, variable) pairs over %s.'
    % (len(cat), ', '.join(sorted(cat.variable.unique()))))
say(cat[['setting', 'pos', 'variable', 'abs_rho', 'eta']]
    .to_string(index=False, float_format=lambda v: '%.4f' % v))
say('')
say('  |Spearman| is UNDEFINED for every one of them -- an unordered categorical has no ranks to')
say('  correlate. Any rule that requires BOTH measures therefore excludes every unordered')
say('  categorical variable by construction, whatever its relationship to the target. That is a')
say('  property of the rule, not a finding about the data.')
say('')

# ---------------------------------------------------------------------------------------------
say('5  DISTANCE CORRELATION -- measured, preserved, NOT used as a criterion')
say('')
say('  The distance-correlation measurements for all eight datasets are preserved in')
say('  g01_measures.csv and in g01_dcor_stability.csv. They are NOT a criterion in any of the')
say('  three configurations under comparison, and no further distance-correlation computation')
say('  was performed. The reason it is not proposed as a threshold statistic is recorded in')
say('  SELECTION_COMPARISON.md section 9 and rests on the seed-sensitivity measurement below.')
say('')
ST = pd.read_csv(os.path.join(EVID, 'g01_dcor_stability.csv'))
if len(ST):
    say('  %d variables measured at three subsample seeds: median spread %.4f, 90th percentile '
        '%.4f, max %.4f, against threshold steps of 0.015.'
        % (len(ST), ST.spread.median(), ST.spread.quantile(0.9), ST.spread.max()))
say('')

io.open(os.path.join(EVID, 'g02b_log.txt'), 'w', encoding='utf-8').write('\n'.join(L))
D.to_csv(os.path.join(EVID, 'g02b_disagreement.csv'), index=False, encoding='utf-8')
CAL.to_csv(os.path.join(EVID, 'g02b_calibration.csv'), index=False, encoding='utf-8')
PV.to_csv(os.path.join(EVID, 'g02b_per_variable.csv'), index=False, encoding='utf-8')
print('')
print('g02b complete')
