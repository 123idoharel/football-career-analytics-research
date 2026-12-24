# -*- coding: utf-8 -*-
"""
_dp -- the shared loader and statistics for the destination-performance EDA.

One row is ONE OBSERVED CLUB-TO-CLUB TRANSFER: a source player-season (the last before the move)
paired with a destination player-season (the first after it), the destination value of a metric
being the target.  The prediction cutoff is `transfer_cutoff`.

The defining structural property of this objective, verified in `d01`: EVERY target is the
destination-season value of a metric that also exists, under exactly the same name, as a
source-side input.  The task is therefore not "predict an outcome" but "predict the same quantity
in a different competitive environment".

Inputs come from `enriched/INPUT_SPECIFICATION.json`, never from `df.columns`.

    import _dp as D
    d = D.load('MID')                 # single-season, development rows
    D.inputs('MID')                   # the 86 candidate inputs
    D.targets('MID')                  # the 10 y_ columns
    D.pairs('MID')                    # [(target, its source-side metric), ...]
"""
import io
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EDA = os.path.dirname(HERE)
DP = os.path.dirname(EDA)
CLASSICAL = os.path.dirname(DP)
FE = os.path.dirname(CLASSICAL)
ENR = os.path.join(FE, 'stage_01_data_construction', 'enriched')
OUT = os.path.join(EDA, 'out')
FIGS = os.path.join(EDA, 'figures')
for _p in (OUT, FIGS):
    if not os.path.isdir(_p):
        os.makedirs(_p)

POS = ['GK', 'DEF', 'MID', 'FWD']
OUTFIELD = ['DEF', 'MID', 'FWD']
SPEC = json.load(io.open(os.path.join(ENR, 'INPUT_SPECIFICATION.json'), encoding='utf-8'))

#  Non-professional predictive inputs.  Everything else in `predictive_inputs` is one of the
#  approved professional metrics (GK 21 / DEF 71 / MID 71 / FWD 68).
NONPRO = ['age', 'height', 'foot', 'minutes', 'matches', 'tier', 'club_tier',
          'mv_season_start_eur', 'mv_pre_transfer_eur', 'inj_count', 'inj_days_out',
          'inj_max_days', 'pos_primary', 'tier_d', 'club_tier_d']
CATEGORICAL = ['foot', 'pos_primary']

#  The destination environment known at the cutoff, and its source-side mirror.  League and club
#  IDENTITY is reference information only (rule 9): build features from it, never pass it.
ENV_D = ['comp_d', 'club_d', 'club_key_d', 'club_family_d', 'club_level_d', 'tier_d', 'fmt_d',
         'season_d', 'season_start_d', 'season_end_d', 'win_start_d', 'win_end_d',
         'tm_arrival_date_d']
ENV_S = ['comp_s', 'club_s', 'club_key_s', 'club_level_s', 'tier_s', 'fmt_s', 'season_s',
         'season_start_s', 'season_end_s', 'win_start_s', 'win_end_s', 'tm_arrival_date_s']
LINK = ['transfer_cutoff', 'gap', 'start_gap_days', 'same_period', 'cross_calendar',
        'arrival_dated', 'within_season_datable', 'is_return', 'same_club_family',
        'internal_club_move', 'transfer_evidence', 'ev_in', 'ev_out', 'ev_pair', 'stratum']

_CACHE = {}


def cell(pos, setting='single'):
    return SPEC['cells']['destination_performance/%s/%s' % (pos, setting)]


def inputs(pos, setting='single'):
    return list(cell(pos, setting)['predictive_inputs'])


def targets(pos, setting='single'):
    return list(cell(pos, setting)['targets'])


def prohibited(pos, setting='single'):
    return list(cell(pos, setting)['prohibited'])


def metrics(pos, setting='single'):
    """The approved professional metrics among the candidate inputs."""
    return [c for c in inputs(pos, setting) if c not in NONPRO]


def pairs(pos, setting='single'):
    """(target, the source-side metric of the same name) for every target.

    This pairing is the objective's backbone and is asserted, not assumed: a target whose
    source-side counterpart were missing would make the persistence framing wrong.
    """
    pi, out = set(inputs(pos, setting)), []
    for t in targets(pos, setting):
        base = t[2:]
        assert base in pi, 'target %s has no source-side metric %r' % (t, base)
        out.append((t, base))
    return out


def load(pos, setting='single', split='development', columns=None):
    """Load one cell.  Development rows by default -- the test split is never read for EDA."""
    key = (pos, setting, split, tuple(columns) if columns else None)
    if key in _CACHE:
        return _CACHE[key]
    p = os.path.join(ENR, 'data', 'destination_performance', '%s_%s.parquet' % (pos, setting))
    d = pd.read_parquet(p, columns=columns)
    if split:
        d = d[d.split == split].reset_index(drop=True)
    _CACHE[key] = d
    return d


def unload(pos=None, setting=None):
    for k in [k for k in list(_CACHE)
              if (pos is None or k[0] == pos) and (setting is None or k[1] == setting)]:
        del _CACHE[k]


#  ---------------------------------------------------------------------------------------------
#  statistics -- identical definitions to the market-value and classification investigations
#  ---------------------------------------------------------------------------------------------
def num(s):
    return pd.to_numeric(s, errors='coerce').to_numpy(float)


def valid(d, col):
    """A boolean MASK of usable rows for `col`.

    `height` and `foot` carry 0 / '' as MISSING, not as a measurement, and the missingness is
    monotone in tier -- so a naive read of those two columns is wrong rather than merely noisy.
    """
    if col not in d.columns:
        return np.zeros(len(d), bool)
    s = d[col]
    if col == 'height':
        v = num(s)
        return np.isfinite(v) & (v > 0)
    if col == 'foot':
        return s.notna().to_numpy() & (s.astype(str).str.strip() != '')
    if col in CATEGORICAL:
        return s.notna().to_numpy()
    v = num(s)
    return np.isfinite(v)


def spearman(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 30:
        return np.nan, int(ok.sum())
    a, b = pd.Series(x[ok]), pd.Series(y[ok])
    if a.nunique() < 2 or b.nunique() < 2:
        return np.nan, int(ok.sum())
    return float(a.corr(b, method='spearman')), int(ok.sum())


def pearson(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 30:
        return np.nan, int(ok.sum())
    a, b = pd.Series(x[ok]), pd.Series(y[ok])
    if a.nunique() < 2 or b.nunique() < 2:
        return np.nan, int(ok.sum())
    return float(a.corr(b, method='pearson')), int(ok.sum())


def partial_rho(x, y, Z):
    """Spearman of x and y after rank-residualising both on the covariates in the LIST Z."""
    ok = np.isfinite(x) & np.isfinite(y)
    for z in Z:
        ok &= np.isfinite(z)
    if ok.sum() < 50:
        return np.nan, int(ok.sum())
    R = np.column_stack([pd.Series(z[ok]).rank().to_numpy() for z in Z] + [np.ones(ok.sum())])
    out = []
    for v in (x, y):
        r = pd.Series(v[ok]).rank().to_numpy()
        beta, *_ = np.linalg.lstsq(R, r, rcond=None)
        out.append(r - R @ beta)
    a, b = pd.Series(out[0]), pd.Series(out[1])
    if a.nunique() < 2 or b.nunique() < 2:
        return np.nan, int(ok.sum())
    return float(a.corr(b, method='spearman')), int(ok.sum())


def describe(v):
    v = v[np.isfinite(v)]
    if not len(v):
        return {}
    q = np.percentile(v, [1, 5, 25, 50, 75, 95, 99])
    return dict(n=len(v), mean=float(v.mean()), sd=float(v.std()),
                p1=q[0], p5=q[1], p25=q[2], median=q[3], p75=q[4], p95=q[5], p99=q[6],
                min=float(v.min()), max=float(v.max()))


class Log(object):
    """Collects printed lines so each script writes its own log beside its output."""

    def __init__(self, name):
        self.name = name
        self.lines = []

    def __call__(self, t=''):
        print(t)
        self.lines.append(str(t))

    def save(self):
        io.open(os.path.join(OUT, '_%s.log' % self.name), 'w',
                encoding='utf-8').write('\n'.join(self.lines) + '\n')


def out(name):
    return os.path.join(OUT, name)
