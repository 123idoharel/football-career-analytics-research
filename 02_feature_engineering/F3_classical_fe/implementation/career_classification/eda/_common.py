# -*- coding: utf-8 -*-
"""
Shared loader for the single-season career-classification EDA.

RULES ENFORCED HERE, not left to each script:
  - development observations only; the test split is never read into any analysis frame
  - inputs come from INPUT_SPECIFICATION.json, never from df.columns
  - single-season setting only; no career-history column exists here to begin with
  - no percentile construction and no general normalization anywhere in this EDA

Run every script from the repository root with:  python -X utf8 -I <script>
"""
import os
import json
import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
ENR = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction', 'enriched')
EDA = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_02_classical', 'career_classification',
                   'eda_single_season')
EV = os.path.join(EDA, 'evidence')
FIG = os.path.join(EDA, 'figures')
for _d in (EV, FIG):
    os.makedirs(_d, exist_ok=True)

SPEC = json.load(open(os.path.join(ENR, 'INPUT_SPECIFICATION.json'), encoding='utf-8'))
POS = ['GK', 'DEF', 'MID', 'FWD']
VER = ['classification_A', 'classification_B']
CLASSES = ['Regular', 'Elite', 'Superstar']          # ordinal, ascending
CLASS_ORD = {c: i for i, c in enumerate(CLASSES)}

# The non-metric candidate inputs, by role.
#
# `club_tier` BELONGS HERE, not in the metric block. It arrived with v3.1 of the shared layer after
# this file was first written, and because it is a predictive_input that is not in the approved
# metric sets it was silently counted as a professional metric -- metrics() returned 72 for DEF
# against the approved 71, and it loaded on a principal component in the deep stage. It is
# competitive context, exactly like `tier`: an ordinal 1-4 standing of the club inside its
# competition-season, naming no club and measuring nothing the player did.
CTX_CORE = ['age', 'minutes', 'matches', 'tier', 'club_tier']
CTX_PHYS = ['height', 'foot']
CTX_ECON = ['mv_start_eur', 'mv_end_eur']
CTX_INJ = ['inj_count', 'inj_days_out', 'inj_max_days']
CTX_POS = ['pos_primary']
NONMETRIC = CTX_CORE + CTX_PHYS + CTX_ECON + CTX_INJ + CTX_POS


def cell(ver, pos):
    return SPEC['cells']['%s/%s/single' % (ver, pos)]


def inputs(ver, pos):
    """The approved candidate input list for this cell."""
    return list(cell(ver, pos)['predictive_inputs'])


def metrics(ver, pos):
    """The professional metrics only: candidate inputs minus the non-metric block."""
    return [c for c in inputs(ver, pos) if c not in NONMETRIC]


def load(ver, pos, dev_only=True):
    """Development rows of one cell. The test split is dropped before anything else."""
    d = pd.read_parquet(os.path.join(ENR, cell(ver, pos)['path'].replace('enriched/', '')))
    if dev_only:
        d = d[d.split == 'development'].copy()
    d['y'] = d.final_class.map(CLASS_ORD).astype('int8')
    return d.reset_index(drop=True)


def valid(d, col):
    """
    Valid-value mask. Stage 1 writes 0 as the MISSING PLACEHOLDER for height and foot, and the
    availability flags mark whether a metric was observed at all. Reading 0 as a measurement would
    silently fabricate data, so every statistic in this EDA is computed over this mask.
    """
    m = d[col].notna()
    if col in ('height', 'foot', 'weight'):
        m &= (d[col] != 0)
    av = 'avail_' + col
    if av in d.columns:
        m &= d[av].fillna(0).astype(bool)
    return m


def cov(d, col):
    return float(valid(d, col).mean())


# ---------------------------------------------------------------- statistics
def cliffs_delta(a, b):
    """
    Cliff's delta: P(a>b) - P(a<b). Nonparametric, bounded [-1,1], no distributional assumption
    and no variance estimate -- appropriate here because several metrics are zero-inflated and the
    Superstar cells hold 7-34 observations.
    """
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    b = np.asarray(b, float)
    b = b[~np.isnan(b)]
    if len(a) < 2 or len(b) < 2:
        return np.nan
    # rank-based O(n log n) form
    allv = np.concatenate([a, b])
    r = pd.Series(allv).rank().values
    ra = r[:len(a)].sum()
    u = ra - len(a) * (len(a) + 1) / 2.0
    return float(2.0 * u / (len(a) * len(b)) - 1.0)


def auc(a, b):
    """AUC of a-vs-b separation; equals (cliffs_delta+1)/2."""
    dl = cliffs_delta(a, b)
    return np.nan if np.isnan(dl) else float((dl + 1.0) / 2.0)


def spearman(x, y):
    x = pd.Series(np.asarray(x, float))
    y = pd.Series(np.asarray(y, float))
    m = x.notna() & y.notna()
    if m.sum() < 8:
        return np.nan
    return float(x[m].rank().corr(y[m].rank()))


def ordinal_trend(d, col):
    """
    Spearman correlation of the metric against the ORDINAL class (Regular<Elite<Superstar),
    computed over valid values only. A monotone class signal is what a classifier can exploit;
    a metric that separates Superstars but not Elite shows up here as a weak trend with a strong
    Superstar-vs-Regular delta, and the two are reported side by side.
    """
    m = valid(d, col)
    return spearman(d.loc[m, col], d.loc[m, 'y'])


def fmt(x, nd=4):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return '     .'
    if isinstance(x, (int, np.integer)):
        return format(int(x), ',d')
    return ('%.' + str(nd) + 'f') % x


class Out(object):
    """Collects a plain-text evidence file and prints it as it goes."""

    def __init__(self, name):
        self.lines = []
        self.path = os.path.join(EV, name)

    def __call__(self, s=''):
        print(s)
        self.lines.append(s)

    def rule(self, ch='=', n=104):
        self(ch * n)

    def head(self, s):
        self()
        self.rule()
        self(s)
        self.rule()

    def save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.lines) + '\n')
        print('\nwritten: %s' % os.path.basename(self.path))
