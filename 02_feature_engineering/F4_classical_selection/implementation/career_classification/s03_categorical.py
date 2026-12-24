# -*- coding: utf-8 -*-
"""
s03 -- how the approved unordered categoricals should be represented for statistical selection.

INVESTIGATION ONLY. Nothing is encoded in the approved datasets; the encodings below are built in
memory to measure what each option would cost and yield. No model is fitted, no cross-validation is
run, and the test split is never read.

The question from the brief: should selection operate on individual indicator columns or on the
original categorical variable as a group?
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

DATA = os.path.join('research', 'academic_research', 'full_research', 'feature_engineering',
                    'stage_02_classical', 'career_classification', 'historical', 'data')
EV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'evidence')
SETTINGS, VERS, POS = ['single', 'multi'], ['clsA', 'clsB'], ['GK', 'DEF', 'MID', 'FWD']
CLS = {'Regular': 0, 'Elite': 1, 'Superstar': 2}
UNORDERED = ['foot', 'pos_primary']
ORDINAL = ['tier', 'tier_best', 'club_tier']
ETA2_MIN, MIN_LEVEL_N = 0.01, 10


def load(v, p, s):
    d = pd.read_parquet(os.path.join(DATA, '%s_%s_%s.parquet' % (v, p, s)))
    return d[d['split'].astype(str).str.lower().eq('development')].reset_index(drop=True)


def cand(v, p, s):
    R = pd.read_csv(os.path.join(DATA, 'registry', 'REG_%s_%s_%s.csv' % (v, p, s)))
    return set(R.query("role == 'candidate'").column)


def group_eta2(col, y, min_n=MIN_LEVEL_N):
    """One-way ANOVA of the ORDINAL TARGET across the levels of the categorical. The effect size
    is eta-squared on exactly the scale used for numeric features, so one threshold serves both."""
    vc = col.value_counts()
    big = [l for l in vc.index if vc[l] >= min_n]
    groups = [y[(col == l).values] for l in big]
    groups = [g for g in groups if len(g) >= 2 and np.ptp(g) > 0]
    if len(groups) < 2:
        return np.nan, len(vc), len(big), 0.0
    F = stats.f_oneway(*groups)[0]
    n, k = sum(len(g) for g in groups), len(groups)
    e = (F * (k - 1)) / (F * (k - 1) + (n - k)) if np.isfinite(F) else np.nan
    retained = float(vc[big].sum() / vc.sum())
    return e, len(vc), len(big), retained


rows, coll_rows = [], []
for s in SETTINGS:
    for v in VERS:
        for p in POS:
            d = load(v, p, s)
            y = d.final_class.map(CLS).values.astype(float)
            cs = cand(v, p, s)
            for c in UNORDERED:
                if c not in cs:
                    continue
                e, nlev, nbig, ret = group_eta2(d[c].astype('object'), y)
                lv = sorted([x for x in d[c].dropna().unique()], key=str)
                prev = {l: float((d[c] == l).mean()) for l in lv}
                X = np.column_stack([np.where(d[c].isna(), np.nan, (d[c] == l).astype(float))
                                     for l in lv])
                m = np.isfinite(X).all(axis=1)
                best = 0.0
                for i in range(X.shape[1]):
                    for j in range(i + 1, X.shape[1]):
                        if np.ptp(X[m, i]) > 0 and np.ptp(X[m, j]) > 0:
                            best = max(best, abs(np.corrcoef(X[m, i], X[m, j])[0, 1]))
                rows.append(dict(setting=s, version=v, pos=p, variable=c, levels=nlev,
                                 levels_ge10=nbig, rows_retained=ret, eta2=e,
                                 passes=bool(np.isfinite(e) and e >= ETA2_MIN),
                                 min_prevalence=min(prev.values()) if prev else np.nan,
                                 max_pairwise_r=best,
                                 onehot_width=len(lv)))

G = pd.DataFrame(rows)
G.to_csv(os.path.join(EV, 's03_categorical.csv'), index=False, encoding='utf-8-sig')

L = []


def P(t=''):
    L.append(t)
    print(t)


P('=' * 98)
P('s03 -- categorical representation for statistical selection')
P('=' * 98)
P()
P('1. WHAT ONE-HOT ENCODING WOULD COST')
P()
P('   %-20s %-12s %7s %9s %12s %12s'
  % ('dataset', 'variable', 'levels', 'width', 'min prev', 'max pair |r|'))
P('   ' + '-' * 78)
for _, r in G.iterrows():
    P('   %-20s %-12s %7d %9d %12.5f %12.3f'
      % ('%s_%s_%s' % (r.version, r.pos, r.setting), r.variable, r.levels, r.onehot_width,
         r.min_prevalence, r.max_pairwise_r))
P()
pp = G[G.variable == 'pos_primary']
ft = G[G.variable == 'foot']
P('   `foot` produces %d-%d indicators. Their pairwise correlation reaches %.3f, which is above'
  % (ft.onehot_width.min(), ft.onehot_width.max(), ft.max_pairwise_r.max()))
P('   the 0.90 redundancy threshold, so the redundancy stage removes the dependent level BY')
P('   ITSELF -- no reference category has to be dropped by hand, and for a two-level variable')
P('   the correlation is exactly 1.000.')
P()
P('   `pos_primary` produces %d-%d indicators, and that is the problem. Their pairwise'
  % (pp.onehot_width.min(), pp.onehot_width.max()))
P('   correlation never exceeds %.3f, so redundancy pruning removes NONE of them, while the'
  % pp.max_pairwise_r.max())
P('   rarest level has prevalence %.5f -- a single row. Encoding it would widen a %d-column'
  % (pp.min_prevalence.min(), 153))
P('   candidate pool by up to %d near-constant columns that the procedure cannot then prune.'
  % pp.onehot_width.max())
P()
P('   s01 also measured that no single pos_primary indicator carries the association: the best')
P('   indicator reaches |rho| 0.11 while the variable as a GROUP reaches Cramer\'s V 0.15. The')
P('   information is in the variable, not in any one of its levels.')

P()
P('2. THE GROUP-LEVEL CRITERION, ON THE SAME SCALE AS THE NUMERIC FEATURES')
P()
P('   Spearman and Cliff\'s delta are undefined for an unordered variable -- there is no order')
P('   to correlate and no direction to dominate. Only the ANOVA criterion transfers, and it')
P('   transfers exactly: a one-way ANOVA of the ORDINAL TARGET across the levels of the')
P('   categorical yields eta-squared on the identical scale, so the same %.2f threshold applies'
  % ETA2_MIN)
P('   with no new parameter. Levels below %d observations are not given their own group.'
  % MIN_LEVEL_N)
P()
P('   %-20s %-12s %7s %10s %9s %10s'
  % ('dataset', 'variable', 'levels', 'used', 'eta2', 'verdict'))
P('   ' + '-' * 74)
for _, r in G.iterrows():
    P('   %-20s %-12s %7d %10d %9.4f %10s'
      % ('%s_%s_%s' % (r.version, r.pos, r.setting), r.variable, r.levels, r.levels_ge10,
         r.eta2, 'SELECT' if r.passes else 'drop'))
P()
P('   The result is position-dependent and football-sensible:')
for p in POS:
    g = ft[ft.pos == p]
    if len(g):
        P('      foot, %-4s eta2 %.4f - %.4f   -> %s'
          % (p, g.eta2.min(), g.eta2.max(),
             '%d of %d cells select' % (int(g.passes.sum()), len(g))))
P('      A defender\'s preferred foot carries essentially no information about his career')
P('      ceiling (eta2 %.4f-%.4f, the smallest value measured anywhere in this study), while'
  % (ft[ft.pos == 'DEF'].eta2.min(), ft[ft.pos == 'DEF'].eta2.max()))
P('      for forwards and goalkeepers it does.')
P()
P('      pos_primary selects in %d of %d cells (eta2 %.4f - %.4f).'
  % (int(pp.passes.sum()), len(pp), pp.eta2.min(), pp.eta2.max()))

P()
P('3. THE ORDINAL VARIABLES ARE NOT TOUCHED')
P()
P('   %s keep their ordinal integer representation and are screened as' % ', '.join(ORDINAL))
P('   numeric features by the ordinary three-measure rule. They are not one-hot encoded, not')
P('   rescaled, and no equal-distance assumption is introduced by the screening -- Spearman and')
P('   Cliff\'s delta are both rank-based, and the ANOVA criterion is used only as a pass/fail')
P('   effect-size gate, never to interpret tier arithmetic.')
P()
P('   s02 measured tier and tier_best at |r| 0.99+, so the redundancy stage retires one of them')
P('   in every dataset -- which of the two depends on the data, not on a hand-written')
P('   preference.')

P()
P('4. RECOMMENDATION')
P()
P('   (a) Encode both unordered variables as one-hot indicators, missing left missing, with NO')
P('       hand-dropped reference level -- the %.2f redundancy stage removes dependent levels' % 0.90)
P('       where they are genuinely dependent and leaves them where they are not.')
P('   (b) Take the SELECTION DECISION AT THE VARIABLE LEVEL, on group eta-squared against the')
P('       same threshold as every numeric feature. A variable is selected or not as a whole.')
P('   (c) When a variable is selected, carry only indicators for levels with at least %d'
  % MIN_LEVEL_N)
P('       observations and pool the remainder into one `__other__` indicator, so no column')
P('       rests on a single row. This is the only new parameter the categorical treatment adds.')
P('   (d) Screen the ordinal tier variables as numeric features, unchanged.')
P()
P('   Rationale for (b): individual-indicator selection would keep whichever level happened to')
P('   separate best in development data and silently discard the rest of the variable, which is')
P('   both a representation decision made by noise and an unstable one in the goalkeeper cells.')
P('   Group-level selection is also what keeps the categorical treatment honest about the fact')
P('   that only one of the three measures is defined for it.')

with open(os.path.join(EV, 's03_categorical.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
print('\nwritten: s03_categorical.csv, s03_categorical.txt')
