# -*- coding: utf-8 -*-
"""
s01 -- relevance measurements for destination-performance feature selection.

The approved market-value methodology is REUSED, not reimplemented: `g00_stats.eta_corrected`,
`g00_stats.feature_groups` and `gsel` are imported from that objective's selection scripts, so
any difference in retention comes from the data and the aggregation rule, never from a second
implementation of the statistics.

For every (dataset, candidate variable, target) this records the two approved relevance measures:

    abs_rho   absolute Spearman rank correlation with the target
    eta       bias-corrected correlation ratio, on the correlation scale

All measurements are on DEVELOPMENT rows only.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.dirname(HERE)
DPROOT = os.path.dirname(SEL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(DPROOT, 'eda', 'scripts'))
sys.path.insert(0, os.path.join(DPROOT, 'final', 'scripts'))
#  the APPROVED market-value selection implementation, imported rather than copied
MVSEL = os.path.join(os.path.dirname(DPROOT), 'market_value', 'final', 'selection', 'scripts')
sys.path.insert(0, MVSEL)

import numpy as np
import pandas as pd

import _dp as D
import g00_stats as G
import gsel

for sub in ('evidence', 'selected'):
    p = os.path.join(SEL, sub)
    if not os.path.isdir(p):
        os.makedirs(p)

LOG = []


def L(s=''):
    LOG.append(s)
    print(s)


L('s01 -- relevance measurements')
L('=' * 112)
L('')
L('Reusing the approved market-value implementation from')
L('   %s' % MVSEL)
L('   gsel.THRESHOLD = %.3f   gsel.REDUNDANCY = %.2f   g00_stats.BINS = %d'
  % (gsel.THRESHOLD, gsel.REDUNDANCY, G.BINS))
L('')


def candidates(pos, setting):
    f = os.path.join(DPROOT, 'final', 'inputs', '%s_%s_inputs.txt' % (pos, setting))
    return [c for c in io.open(f, encoding='utf-8').read().split('\n') if c]


def dataset(pos, setting):
    return pd.read_parquet(os.path.join(DPROOT, 'final', 'data',
                                        'DP_%s_%s.parquet' % (pos, setting)))


def is_cat(col):
    """Unordered categorical?

    The approved raw inputs `foot` and `pos_primary` are unordered.  In the multi setting
    `pos_primary` is slotted, so the column is `pos_primary_s1` - testing bare membership misses
    it, hands a string column to the numeric path and leaves BOTH measures undefined, which would
    drop an approved raw input from three datasets without saying so.
    """
    return col in set(D.CATEGORICAL) or (col.endswith('_s1') and col[:-3] in set(D.CATEGORICAL))


def category(col, pos, setting):
    """raw / engineered / historical -- the three categories the review asks to distinguish."""
    if col.startswith(('HA', 'HB[', 'HC', 'HD', 'HG_')):
        return 'historical'
    if col.startswith('fe_'):
        return 'engineered'
    return 'raw'


rows, cats = [], []
for setting in ('single', 'multi'):
    for pos in D.POS:
        d = dataset(pos, setting)
        dev = d[d['split'] == 'development'].reset_index(drop=True)
        cand = candidates(pos, setting)
        tgts = list(D.targets(pos, setting))
        catcols = [c for c in cand if is_cat(c)]
        #  the approved categorical procedure: pool levels held by fewer than MIN_PLAYERS players
        plan = gsel.pooling_plan(dev, catcols, 'pid') if catcols else {}
        L('%-4s %-6s %6d dev rows | %3d candidates (%d categorical) | %2d targets'
          % (pos, setting, len(dev), len(cand), len(catcols), len(tgts)))
        for c in cand:
            cat = is_cat(c)
            if cat:
                vals = gsel.apply_pooling(dev[c], plan[c]) if c in plan else dev[c].to_numpy()
                x = None
            else:
                vals = None
                x = D.num(dev[c])
            for t in tgts:
                y = D.num(dev[t])
                if cat:
                    arho = np.nan                      # undefined for an unordered categorical
                    g = G.feature_groups(vals, True)
                else:
                    arho = abs(D.spearman(x, y)[0])
                    g = G.feature_groups(x, False)
                if g is None:
                    eta = np.nan
                else:
                    m = np.isfinite(y) & pd.notna(pd.Series(g))
                    eta = (G.eta_corrected(np.asarray(g)[m], y[m])[0] if m.sum() >= 3 * G.BINS
                           else np.nan)
                rows.append(dict(setting=setting, pos=pos, variable=c, target=t[2:],
                                 abs_rho=arho, eta=eta, is_categorical=cat))
            cats.append(dict(setting=setting, pos=pos, variable=c,
                             category=category(c, pos, setting), is_categorical=cat))
        del d, dev

M = pd.DataFrame(rows)
C = pd.DataFrame(cats).drop_duplicates(subset=['setting', 'pos', 'variable'])
M.to_csv(os.path.join(SEL, 'evidence', 's01_measures.csv'), index=False, encoding='utf-8')
C.to_csv(os.path.join(SEL, 'evidence', 's01_categories.csv'), index=False, encoding='utf-8')

L('')
L('%d measured (dataset, variable, target) cells over %d dataset-variables'
  % (len(M), M.groupby(['setting', 'pos', 'variable']).ngroups))
L('')
L('Candidate pool by category:')
L('')
L('   %-8s %-5s %7s %12s %12s %8s' % ('setting', 'pos', 'raw', 'engineered', 'historical',
                                      'total'))
for setting in ('single', 'multi'):
    for pos in D.POS:
        s = C[(C.setting == setting) & (C['pos'] == pos)]
        L('   %-8s %-5s %7d %12d %12d %8d'
          % (setting, pos, (s.category == 'raw').sum(), (s.category == 'engineered').sum(),
             (s.category == 'historical').sum(), len(s)))
L('   %-8s %-5s %7d %12d %12d %8d'
  % ('TOTAL', '', (C.category == 'raw').sum(), (C.category == 'engineered').sum(),
     (C.category == 'historical').sum(), len(C)))
L('')
L('Measure distribution (development rows, best value over the target vector):')
L('')
best = M.groupby(['setting', 'pos', 'variable']).agg(
    abs_rho=('abs_rho', 'max'), eta=('eta', 'max')).reset_index().merge(
    C, on=['setting', 'pos', 'variable'])
L('   %-12s %8s %8s %8s %8s %8s' % ('category', 'n', 'med rho', 'max rho', 'med eta', 'max eta'))
for cat in ('raw', 'engineered', 'historical'):
    s = best[best.category == cat]
    L('   %-12s %8d %8.4f %8.4f %8.4f %8.4f'
      % (cat, len(s), s.abs_rho.median(), s.abs_rho.max(), s.eta.median(), s.eta.max()))
L('')
L('   undefined abs_rho (unordered categoricals): %d dataset-variables'
  % int(best.abs_rho.isna().sum()))
L('   undefined eta                             : %d dataset-variables'
  % int(best.eta.isna().sum()))
L('')
L('=' * 112)
io.open(os.path.join(SEL, 'evidence', '_s01.log'), 'w',
        encoding='utf-8').write('\n'.join(LOG) + '\n')
print('')
print('wrote selection/evidence/s01_measures.csv, s01_categories.csv, _s01.log')
