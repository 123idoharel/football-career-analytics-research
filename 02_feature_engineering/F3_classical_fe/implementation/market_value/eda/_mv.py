# -*- coding: utf-8 -*-
"""
Shared loader and measurement helpers for the market-value single-season EDA.

Three rules, enforced here so that no analysis script can break them:

  1.  DEVELOPMENT ROWS ONLY.  `load()` drops `split != 'development'` before returning anything.
      The test split is never read by any script in this directory.
  2.  INPUTS COME FROM THE SPECIFICATION, never from `df.columns`.  The schema also carries
      availability indicators, reference keys, outcome-period columns, the absolute future
      valuations and the excluded fields.
  3.  A VALUE IS USED ONLY WHERE IT IS VALID.  `valid()` masks NULL, the placeholder 0 for
      height, and rows whose `avail_<metric>` indicator is false.

No model is fitted anywhere in this directory, nothing is imputed, nothing is normalised and no
selection decision is taken.  Every number is a description of the development population.
"""
import io
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EDA = os.path.dirname(HERE)
MV = os.path.dirname(EDA)
FE = os.path.dirname(os.path.dirname(MV))
ENR = os.path.join(FE, 'stage_01_data_construction', 'enriched')
EVID = os.path.join(EDA, 'evidence')
FIGS = os.path.join(EDA, 'figures')

POS = ['GK', 'DEF', 'MID', 'FWD']
OUTFIELD = ['DEF', 'MID', 'FWD']
HORIZONS = [1, 2, 3]
TARGETS = ['y_1', 'y_2', 'y_3']

SPEC = json.load(io.open(os.path.join(ENR, 'INPUT_SPECIFICATION.json'), encoding='utf-8'))

#  ---------------------------------------------------------------------------------------------
#  The input taxonomy.  These twelve names are the non-metric candidate inputs of the approved
#  shared raw layer; everything else in `predictive_inputs` is an approved professional metric.
#  `pos_primary` is an unordered categorical, candidate on outfield and supporting on GK.
#  ---------------------------------------------------------------------------------------------
ECONOMIC = ['mv_season_start_eur', 'mv_season_end_eur']
EXPOSURE = ['minutes', 'matches']
CONTEXT = ['tier', 'club_tier']
PHYSICAL = ['height', 'foot']
AGE = ['age']
INJURY = ['inj_count', 'inj_days_out', 'inj_max_days']
CATEGORICAL = ['foot', 'pos_primary']

CATEGORY = {}
for _n in ECONOMIC:
    CATEGORY[_n] = 'economic'
for _n in EXPOSURE:
    CATEGORY[_n] = 'exposure'
for _n in CONTEXT:
    CATEGORY[_n] = 'context'
for _n in PHYSICAL:
    CATEGORY[_n] = 'physical'
for _n in AGE:
    CATEGORY[_n] = 'age'
for _n in INJURY:
    CATEGORY[_n] = 'injury'
CATEGORY['pos_primary'] = 'role'


def cell(pos, setting='single'):
    return SPEC['cells']['market_value/%s/%s' % (pos, setting)]


def inputs(pos, setting='single'):
    """The approved raw candidate inputs for a cell, in specification order."""
    c = cell(pos, setting)
    if setting == 'multi':
        return list(c['predictive_inputs_by_depth']['5'])
    return list(c['predictive_inputs'])


def metrics(pos, setting='single'):
    """The approved professional metrics -- the candidate inputs that are not the non-metric block."""
    return [c for c in inputs(pos, setting) if c not in CATEGORY]


def nonmetrics(pos, setting='single'):
    return [c for c in inputs(pos, setting) if c in CATEGORY]


def category_of(name):
    return CATEGORY.get(name, 'professional')


_CACHE = {}


def load(pos, setting='single'):
    """Development rows of one cell.  The test split is dropped before the frame is returned."""
    key = (pos, setting)
    if key not in _CACHE:
        path = os.path.join(ENR, 'data', 'market_value', '%s_%s.parquet' % (pos, setting))
        d = pd.read_parquet(path)
        d = d[d.split == 'development'].reset_index(drop=True)
        _CACHE[key] = d
    return _CACHE[key]


def unload(pos=None, setting=None):
    """Drop cached frames.

    The multi-season panels are 400-900 columns over 12k-61k rows; holding all four in memory at
    once exhausts the process.  A script that walks the positions should release each one when it
    is done with it.  This changes nothing about what is read -- `load()` re-reads from the same
    parquet and re-applies the same development-rows-only rule.
    """
    for key in [k for k in list(_CACHE)
                if (pos is None or k[0] == pos) and (setting is None or k[1] == setting)]:
        del _CACHE[key]


def valid(d, name):
    """Boolean mask of rows where `name` carries a usable observed value."""
    if name not in d.columns:
        return pd.Series(False, index=d.index)
    v = d[name]
    m = v.notna()
    av = 'avail_' + name
    if av in d.columns:
        m &= d[av].astype('boolean').fillna(False).astype(bool)
    if name == 'height':
        m &= (v != 0)
    if name in ('foot', 'pos_primary'):
        m &= v.astype(str).str.strip().ne('') & v.astype(str).str.lower().ne('nan')
    return m


def target_mask(d, h):
    """Rows of a development frame that carry the horizon-h target."""
    return d['has_t%d' % h].astype('boolean').fillna(False).astype(bool) & d['y_%d' % h].notna()


def pair(d, name, h):
    """(x, y) arrays for one input against one horizon, on their common valid rows."""
    m = valid(d, name) & target_mask(d, h)
    x = pd.to_numeric(d.loc[m, name], errors='coerce')
    y = d.loc[m, 'y_%d' % h]
    ok = x.notna() & y.notna()
    return x[ok].to_numpy(float), y[ok].to_numpy(float)


#  ---------------------------------------------------------------------------------------------
#  Measures
#  ---------------------------------------------------------------------------------------------

def spearman(x, y):
    """Spearman rho with average ranks, on the pairs where both sides are observed.

    Non-finite pairs are dropped rather than propagated: several inputs (age, club_tier) carry a
    small amount of genuine missingness, and a single NaN would otherwise return nan for the
    whole measurement.
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3:
        return np.nan
    rx = pd.Series(x).rank().to_numpy()
    ry = pd.Series(y).rank().to_numpy()
    if rx.std() == 0 or ry.std() == 0:
        return np.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def pearson(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def dcor(x, y, cap=4000, seed=20261222):
    """Distance correlation -- zero only under independence, so it sees non-monotone structure.

    Subsampled at `cap` because the statistic is O(n^2) in memory.
    """
    n = len(x)
    if n < 20:
        return np.nan
    if n > cap:
        idx = np.random.default_rng(seed).choice(n, cap, replace=False)
        x, y = x[idx], y[idx]
    a = np.abs(x[:, None] - x[None, :])
    b = np.abs(y[:, None] - y[None, :])
    A = a - a.mean(0)[None, :] - a.mean(1)[:, None] + a.mean()
    B = b - b.mean(0)[None, :] - b.mean(1)[:, None] + b.mean()
    dcov2 = (A * B).mean()
    dvx, dvy = (A * A).mean(), (B * B).mean()
    if dvx <= 0 or dvy <= 0:
        return np.nan
    return float(np.sqrt(max(dcov2, 0.0) / np.sqrt(dvx * dvy)))


def binned(x, y, q=10):
    """Mean target per quantile bin of x.  Returns (edges, means, counts).

    Reported as a readable profile, never as a feature: binning as a feature form was measured
    and rejected in the career-classification study, and is not re-proposed here.
    """
    if len(x) < 5 * q:
        q = max(3, len(x) // 20)
    try:
        b = pd.qcut(pd.Series(x), q, duplicates='drop')
    except (ValueError, IndexError):
        return None
    g = pd.DataFrame({'x': x, 'y': y}).groupby(b, observed=True)
    return (g.x.mean().to_numpy(), g.y.mean().to_numpy(), g.y.size().to_numpy())


def curvature(x, y):
    """Extra variance a quadratic in rank(x) explains over a linear term, as a plain R^2 gain.

    A description of shape, not a fitted feature: no coefficient is kept and nothing is predicted.
    """
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 50:
        return np.nan
    r = pd.Series(x).rank(pct=True).to_numpy()
    if np.std(r) == 0 or np.std(y) == 0:
        return np.nan
    y0 = y - y.mean()
    X1 = np.column_stack([np.ones_like(r), r])
    X2 = np.column_stack([np.ones_like(r), r, r ** 2])

    def r2(X):
        beta, _, _, _ = np.linalg.lstsq(X, y0, rcond=None)
        resid = y0 - X.dot(beta)
        return 1.0 - resid.dot(resid) / y0.dot(y0)
    return float(r2(X2) - r2(X1))


def boot_ci(x, y, stat=spearman, draws=300, seed=20261222, alpha=0.05):
    """Percentile bootstrap interval for a two-sample statistic."""
    n = len(x)
    if n < 30:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    vals = np.empty(draws)
    for i in range(draws):
        idx = rng.integers(0, n, n)
        vals[i] = stat(x[idx], y[idx])
    vals = vals[np.isfinite(vals)]
    if len(vals) < draws // 3:
        return (np.nan, np.nan)
    return (float(np.quantile(vals, alpha / 2)), float(np.quantile(vals, 1 - alpha / 2)))


def describe(v):
    """A compact distribution summary used by several scripts."""
    v = pd.Series(v).dropna().to_numpy(float)
    if len(v) == 0:
        return {}
    return dict(n=len(v), mean=float(v.mean()), sd=float(v.std(ddof=1)) if len(v) > 1 else 0.0,
                p01=float(np.quantile(v, 0.01)), p25=float(np.quantile(v, 0.25)),
                median=float(np.median(v)), p75=float(np.quantile(v, 0.75)),
                p99=float(np.quantile(v, 0.99)), zero_share=float((v == 0).mean()),
                skew=float(pd.Series(v).skew()))


#  ---------------------------------------------------------------------------------------------
#  Output
#  ---------------------------------------------------------------------------------------------

def out(name, frame=None, text=None):
    """Write one evidence artefact into eda/evidence/."""
    if not os.path.isdir(EVID):
        os.makedirs(EVID)
    path = os.path.join(EVID, name)
    if frame is not None:
        frame.to_csv(path, index=False, encoding='utf-8')
    else:
        with io.open(path, 'w', encoding='utf-8') as fh:
            fh.write(text if text is not None else '')
    return path


class Log(object):
    """Collects printed lines so a script's console output is also written to evidence/."""

    def __init__(self, name):
        self.name = name
        self.lines = []

    def __call__(self, s=''):
        self.lines.append(s)
        print(s)

    def head(self, title):
        self('')
        self('=' * 104)
        self('   ' + title)
        self('=' * 104)

    def sec(self, title):
        self('')
        self(title)
        self('-' * 104)

    def save(self):
        out(self.name, text='\n'.join(self.lines) + '\n')
