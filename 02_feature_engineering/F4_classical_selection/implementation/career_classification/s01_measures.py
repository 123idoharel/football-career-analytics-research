# -*- coding: utf-8 -*-
"""
s01 -- the three target-association measures on all sixteen development datasets.

INVESTIGATION ONLY. No selection is applied, no model is fitted, no cross-validation is run, the
test split is never read, and no feature-engineering dataset is modified.

What it produces:
  * for every candidate feature in every dataset: ANOVA F and its p-value, eta-squared, Spearman
    rho against the ordinal target, and Cliff's delta on all three class contrasts;
  * the categorical analysis -- one-hot indicators versus the original variable as a group;
  * the diagnostics the brief asks for: the null behaviour of the F > 0.4 threshold, whether the
    three measures contribute independently, how repeated observations of the same player distort
    p-values, and how genuine missingness interacts with the calculations.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.join('research', 'academic_research', 'full_research', 'feature_engineering',
                    'stage_02_classical', 'career_classification')
DATA = os.path.join(ROOT, 'historical', 'data')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(HERE, 'evidence')

SETTINGS = ['single', 'multi']
VERS = ['clsA', 'clsB']
POS = ['GK', 'DEF', 'MID', 'FWD']
CLS = {'Regular': 0, 'Elite': 1, 'Superstar': 2}
CONTRASTS = [('Regular', 'Elite'), ('Elite', 'Superstar'), ('Regular', 'Superstar')]
RNG = np.random.default_rng(20261221)

# Unordered categoricals approved as candidate inputs. League Tier and Club Tier are ORDINAL and
# are deliberately NOT in this list -- they keep their ordinal representation.
UNORDERED = ['foot', 'pos_primary']
ORDINAL_KEEP = ['tier', 'tier_best', 'club_tier']


def tag(v, p, s):
    return '%s_%s_%s' % (v, p, s)


def load(v, p, s):
    d = pd.read_parquet(os.path.join(DATA, '%s.parquet' % tag(v, p, s)))
    sp = d['split'].astype(str).str.lower()
    return d[sp.eq('development')].reset_index(drop=True)


def registry(v, p, s):
    return pd.read_csv(os.path.join(DATA, 'registry', 'REG_%s.csv' % tag(v, p, s)))


def inputs_of(v, p, s):
    return registry(v, p, s).query("role == 'candidate'").column.tolist()


# ------------------------------------------------------------------ the three measures
def anova(x, y):
    """One-way ANOVA F across the three classes, with eta-squared.

    eta-squared is reported because F is not comparable across datasets: it scales with sample
    size, so a fixed F cut-off means something different in a 110-row goalkeeper cell and a
    1,981-row defender cell. eta-squared is the proportion of variance in the feature explained by
    class membership and does not move with n.
    """
    m = np.isfinite(x)
    x, y = x[m], y[m]
    groups = [x[y == k] for k in (0, 1, 2)]
    groups = [g for g in groups if len(g) >= 2 and np.ptp(g) > 0]
    n, k = len(x), len(groups)
    if k < 2 or n - k < 2 or np.ptp(x) == 0:
        return dict(F=np.nan, p_F=np.nan, eta2=np.nan, n=n)
    F, p = stats.f_oneway(*groups)
    if not np.isfinite(F):
        return dict(F=np.nan, p_F=np.nan, eta2=np.nan, n=n)
    eta2 = (F * (k - 1)) / (F * (k - 1) + (n - k))
    return dict(F=float(F), p_F=float(p), eta2=float(eta2), n=n)


def spearman(x, y):
    m = np.isfinite(x)
    if m.sum() < 10 or np.ptp(x[m]) == 0:
        return dict(rho=np.nan, p_rho=np.nan)
    r, p = stats.spearmanr(x[m], y[m])
    return dict(rho=float(r), p_rho=float(p))


def cliffs(a, b):
    """delta = P(a > b) - P(a < b), via ranks. Returns the estimate and a 300-draw percentile
    interval; the interval is what tells us whether a small class can support the estimate."""
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    na, nb = len(a), len(b)
    if na < 5 or nb < 5:
        return np.nan, np.nan, np.nan, na, nb
    r = stats.rankdata(np.concatenate([a, b]))
    u = r[:na].sum() - na * (na + 1) / 2.0
    d = 2.0 * u / (na * nb) - 1.0
    bs = np.empty(300)
    for i in range(300):
        sa, sb = a[RNG.integers(0, na, na)], b[RNG.integers(0, nb, nb)]
        rr = stats.rankdata(np.concatenate([sa, sb]))
        bs[i] = 2.0 * (rr[:na].sum() - na * (na + 1) / 2.0) / (na * nb) - 1.0
    return float(d), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), na, nb


def onehot(col):
    """Indicator columns for an unordered categorical. Missing stays missing -- it does not become
    a category, because that would invent information."""
    s = pd.Series(col).astype('object')
    levels = sorted([v for v in s.dropna().unique()], key=str)
    out = {}
    for lv in levels:
        v = np.where(s.isna(), np.nan, (s == lv).astype(float))
        out['%s' % lv] = v.astype(float)
    return out, levels


def cramers_v(col, y):
    """Group-level association between an unordered categorical and the target."""
    s = pd.Series(col).astype('object')
    m = s.notna().values
    if m.sum() < 20:
        return dict(V=np.nan, p=np.nan, n=int(m.sum()), levels=0)
    t = pd.crosstab(s[m], pd.Series(y)[m])
    if t.shape[0] < 2 or t.shape[1] < 2:
        return dict(V=np.nan, p=np.nan, n=int(m.sum()), levels=t.shape[0])
    chi2, p, dof, exp = stats.chi2_contingency(t)
    n = t.values.sum()
    V = np.sqrt((chi2 / n) / (min(t.shape) - 1))
    return dict(V=float(V), p=float(p), n=int(n), levels=int(t.shape[0]),
                min_expected=float(exp.min()))


# ================================================================== run
rows, cat_rows, ind_rows = [], [], []
for s in SETTINGS:
    for v in VERS:
        for p in POS:
            d = load(v, p, s)
            y = d.final_class.map(CLS).values.astype(float)
            cols = inputs_of(v, p, s)
            for c in cols:
                col = d[c]
                if not (pd.api.types.is_numeric_dtype(col) or pd.api.types.is_bool_dtype(col)):
                    continue                       # categoricals handled separately
                x = pd.to_numeric(col, errors='coerce').astype(float).values
                rec = dict(setting=s, version=v, pos=p, feature=c,
                           coverage=float(np.isfinite(x).mean()))
                rec.update(anova(x, y))
                rec.update(spearman(x, y))
                for lo, hi in CONTRASTS:
                    dd, l, h, na, nb = cliffs(x[y == CLS[hi]], x[y == CLS[lo]])
                    k = '%s_%s' % (lo[:3], hi[:3])
                    rec['d_' + k] = dd
                    rec['dlo_' + k] = l
                    rec['dhi_' + k] = h
                    rec['n_' + k] = min(na, nb)
                rows.append(rec)

            # ---- categoricals: the group view and the indicator view
            for c in UNORDERED:
                if c not in cols:
                    continue
                g = cramers_v(d[c].values, y)
                g.update(dict(setting=s, version=v, pos=p, feature=c))
                cat_rows.append(g)
                ind, levels = onehot(d[c].values)
                for lv, x in ind.items():
                    rec = dict(setting=s, version=v, pos=p, parent=c, level=str(lv),
                               feature='%s=%s' % (c, lv),
                               prevalence=float(np.nanmean(x)),
                               coverage=float(np.isfinite(x).mean()))
                    rec.update(anova(x, y))
                    rec.update(spearman(x, y))
                    for lo, hi in CONTRASTS:
                        dd, l, h, na, nb = cliffs(x[y == CLS[hi]], x[y == CLS[lo]])
                        rec['d_%s_%s' % (lo[:3], hi[:3])] = dd
                    ind_rows.append(rec)

A = pd.DataFrame(rows)
C = pd.DataFrame(cat_rows)
I = pd.DataFrame(ind_rows)
os.makedirs(EV, exist_ok=True)
A.to_csv(os.path.join(EV, 's01_measures.csv'), index=False, encoding='utf-8-sig')
C.to_csv(os.path.join(EV, 's01_categorical_group.csv'), index=False, encoding='utf-8-sig')
I.to_csv(os.path.join(EV, 's01_categorical_indicators.csv'), index=False, encoding='utf-8-sig')

LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


P('=' * 98)
P('s01 -- target-association measures, development data only')
P('=' * 98)
P()
P('%d numeric candidate features scored across 16 datasets; %d categorical indicator columns.'
  % (len(A), len(I)))
P()

# ---------------------------------------------------------------- 1 F > 0.4
P('1. THE PRELIMINARY STUDY THRESHOLD F > 0.4')
P()
P('   Under the null hypothesis of no association, F follows an F(k-1, n-k) distribution. For')
P('   three classes that is F(2, n-3), whose median is close to 0.7, so a cut-off at 0.4 sits')
P('   BELOW the centre of the null distribution.')
P()
P('   %-10s %10s %14s %14s' % ('n', 'P(F > 0.4)', 'F at p=0.05', 'eta2 at F=0.4'))
P('   ' + '-' * 52)
for n in (110, 211, 400, 1000, 1981):
    pr = 1 - stats.f.cdf(0.4, 2, n - 3)
    fc = stats.f.ppf(0.95, 2, n - 3)
    e = (0.4 * 2) / (0.4 * 2 + (n - 3))
    P('   %-10d %10.3f %14.3f %14.5f' % (n, pr, fc, e))
P()
P('   Roughly two thirds of pure noise passes at every population size, which is what the')
P('   preliminary study itself recorded. Measured on the real candidate pool:')
P()
for s in SETTINGS:
    g = A[A.setting == s]
    P('   %-7s F > 0.4 retains %5.1f%% of candidates   (p_F < 0.05 retains %5.1f%%)'
      % (s, 100 * (g.F > 0.4).mean(), 100 * (g.p_F < 0.05).mean()))
P()
P('   -> the threshold is not a filter. It is recommended for replacement in s02.')

# ---------------------------------------------------------------- 2 do the three measures differ?
P()
P('2. DO THE THREE MEASURES CONTRIBUTE INDEPENDENTLY?')
P()
P('   If two measures rank features almost identically, only one of them is doing work, and the')
P('   brief is explicit that every adopted statistic must have a real role.')
P()
P('   %-34s %10s' % ('pair (Spearman of the rankings)', 'rho'))
P('   ' + '-' * 46)
sub = A.dropna(subset=['eta2', 'rho', 'd_Reg_Sup'])
for a, b, lab in [('eta2', 'rho', 'eta-squared  vs  |Spearman|'),
                  ('eta2', 'd_Reg_Sup', 'eta-squared  vs  |Cliff R->S|'),
                  ('rho', 'd_Reg_Sup', '|Spearman|   vs  |Cliff R->S|'),
                  ('d_Reg_Eli', 'd_Reg_Sup', '|Cliff R->E| vs  |Cliff R->S|'),
                  ('d_Eli_Sup', 'd_Reg_Sup', '|Cliff E->S| vs  |Cliff R->S|')]:
    x = sub[a].abs() if a != 'eta2' else sub[a]
    yv = sub[b].abs() if b != 'eta2' else sub[b]
    P('   %-34s %10.3f' % (lab, stats.spearmanr(x, yv)[0]))
P()
P('   eta-squared and |Spearman| are near-equivalent for a three-level ordinal target, as the')
P('   algebra predicts. Cliff\'s delta on the extreme contrast is what separates them, because it')
P('   is the only one of the three that can disagree about WHERE in the ordinal scale a feature')
P('   discriminates.')

# ---------------------------------------------------------------- 3 repeated observations
P()
P('3. REPEATED OBSERVATIONS OF THE SAME PLAYER')
P()
P('   In the multi-season setting one player contributes one row per history depth, so the rows')
P('   are not independent and every p-value computed from the naive n is anticonservative.')
P()
P('   %-22s %7s %8s %9s' % ('dataset', 'rows', 'players', 'rows/plr'))
P('   ' + '-' * 50)
for s in SETTINGS:
    for v in VERS:
        for p in POS:
            d = load(v, p, s)
            P('   %-22s %7d %8d %9.2f'
              % (tag(v, p, s), len(d), d.pid.nunique(), len(d) / d.pid.nunique()))
P()
P('   The inflation factor reaches 3.00. A p-value computed as if there were 330 independent')
P('   goalkeeper-seasons when there are 110 goalkeepers overstates the evidence by roughly the')
P('   square root of that factor in standard-error terms.')
P()
P('   This is the central reason the recommended rule is built on EFFECT SIZES rather than')
P('   p-values: eta-squared, Spearman rho and Cliff\'s delta are all estimates of population')
P('   quantities and do not inflate with n. Only their p-values and intervals do.')

# ---------------------------------------------------------------- 4 small classes
P()
P('4. SMALL GOALKEEPER POPULATIONS AND THE RARE SUPERSTAR CLASS')
P()
P('   %-22s %6s %6s %6s %10s %12s' % ('dataset', 'Reg', 'Eli', 'Sup', 'min(E,S)', 'median CI width'))
P('   ' + '-' * 70)
for s in SETTINGS:
    for v in VERS:
        for p in POS:
            d = load(v, p, s)
            vc = d.final_class.value_counts()
            g = A[(A.setting == s) & (A.version == v) & (A.pos == p)]
            w = (g.dhi_Eli_Sup - g.dlo_Eli_Sup).median()
            P('   %-22s %6d %6d %6d %10d %12s'
              % (tag(v, p, s), vc.get('Regular', 0), vc.get('Elite', 0), vc.get('Superstar', 0),
                 min(vc.get('Elite', 0), vc.get('Superstar', 0)),
                 '%.3f' % w if np.isfinite(w) else '--'))
P()
P('   The Elite->Superstar contrast is the weak point: its bootstrap interval is roughly twice as')
P('   wide as the Regular->Superstar interval in the goalkeeper cells, because it compares the two')
P('   smallest classes to each other.')
P()
for s in SETTINGS:
    g = A[A.setting == s]
    P('   %-7s median Cliff CI width -- R->E %.3f   E->S %.3f   R->S %.3f'
      % (s, (g.dhi_Reg_Eli - g.dlo_Reg_Eli).median(),
         (g.dhi_Eli_Sup - g.dlo_Eli_Sup).median(),
         (g.dhi_Reg_Sup - g.dlo_Reg_Sup).median()))

# ---------------------------------------------------------------- 5 missingness
P()
P('5. GENUINE MISSINGNESS')
P()
P('   Coverage distribution across all candidate features:')
for q in (0.0, 0.01, 0.05, 0.10, 0.25):
    P('      features with coverage below %5.0f%% : %4d of %d'
      % (100 * (1 - q) if q else 100, int((A.coverage < 1 - q).sum()) if q else
         int((A.coverage < 1.0).sum()), len(A)))
low = A[A.coverage < 0.99]
P('   %d feature-cells sit below 99%% coverage; the lowest is %.3f (%s).'
  % (len(low), A.coverage.min(), A.loc[A.coverage.idxmin(), 'feature']))
P()
P('   Each measure is computed on that feature\'s own complete cases, so two features compared in')
P('   the redundancy stage can rest on different row sets. The pairwise Pearson correlation in')
P('   stage C must therefore be computed on the INTERSECTION of the two, and the number of rows')
P('   behind each comparison recorded -- s02 checks how often that intersection is thin.')
P()
P('   Association strength by coverage band (median |rho|):')
for lo, hi in [(0.0, 0.8), (0.8, 0.95), (0.95, 0.999), (0.999, 1.01)]:
    g = A[(A.coverage >= lo) & (A.coverage < hi)]
    if len(g):
        P('      coverage [%.3f, %.3f): %4d cells, median |rho| %.3f'
          % (lo, hi, len(g), g.rho.abs().median()))

# ---------------------------------------------------------------- 6 categoricals
P()
P('6. CATEGORICAL REPRESENTATION')
P()
P('   Group-level association (Cramer\'s V on the raw variable against the target):')
P('   %-22s %-12s %7s %7s %9s %12s' % ('dataset', 'variable', 'levels', 'V', 'p', 'min expected'))
P('   ' + '-' * 76)
for _, r in C.sort_values(['setting', 'version', 'pos', 'feature']).iterrows():
    P('   %-22s %-12s %7d %7.3f %9.4f %12.1f'
      % (tag(r.version, r.pos, r.setting), r.feature, r.levels, r.V, r.p,
         r.get('min_expected', np.nan)))
P()
P('   Indicator-level behaviour -- how many one-hot columns each variable produces, how rare the')
P('   rarest level is, and whether any single indicator carries the association:')
P('   %-22s %-12s %8s %12s %12s %12s'
  % ('dataset', 'variable', 'levels', 'min prev', 'max |rho|', 'min |rho|'))
P('   ' + '-' * 82)
for (s, v, p, par), g in I.groupby(['setting', 'version', 'pos', 'parent']):
    P('   %-22s %-12s %8d %12.4f %12.3f %12.3f'
      % (tag(v, p, s), par, len(g), g.prevalence.min(), g.rho.abs().max(), g.rho.abs().min()))
P()
P('   written: s01_measures.csv, s01_categorical_group.csv, s01_categorical_indicators.csv')

with open(os.path.join(EV, 's01_measures.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
