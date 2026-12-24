# -*- coding: utf-8 -*-
"""
s02 -- aggregation rules x thresholds, with the approved redundancy procedure.

The market-value rule takes the BEST value of each measure over the three prediction horizons
(`gsel.relevance` uses `np.nanmax`), so its natural extension to this objective is the best value
over the target vector.  Four alternatives that account for several targets are compared against
it.  Every rule uses the same two approved measures and is followed by the same approved Pearson
redundancy procedure at |r| >= 0.90.

    any      max over targets            >= t      the market-value rule, extended
    top2     mean of the two largest     >= t      the summary used throughout feature engineering
    mean     mean over targets           >= t
    median   median over targets         >= t
    k2       at least TWO targets        >= t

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
MVSEL = os.path.join(os.path.dirname(DPROOT), 'market_value', 'final', 'selection', 'scripts')
sys.path.insert(0, MVSEL)

import numpy as np
import pandas as pd

import _dp as D
import gsel

THRESHOLDS = [0.100, 0.085, 0.070, 0.050]
RULES = ['any', 'top2', 'mean', 'median', 'k2']

M = pd.read_csv(os.path.join(SEL, 'evidence', 's01_measures.csv'))
C = pd.read_csv(os.path.join(SEL, 'evidence', 's01_categories.csv'))
CATMAP = {(r.setting, r['pos'], r.variable): r.category for _, r in C.iterrows()}

LOG = []


def L(s=''):
    LOG.append(s)
    print(s)


def aggregate(vals, rule, t):
    """Does this measure, aggregated over the target vector by `rule`, reach `t`?

    Returns (passes, reported_value).  NaNs are ignored; a measure undefined on every target
    returns (False, nan), which is how an unordered categorical's Spearman behaves.
    """
    v = np.asarray(vals, float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return False, np.nan
    s = np.sort(v)[::-1]
    if rule == 'any':
        x = s[0]
    elif rule == 'top2':
        x = float(np.mean(s[:2])) if s.size >= 2 else s[0]
    elif rule == 'mean':
        x = float(np.mean(v))
    elif rule == 'median':
        x = float(np.median(v))
    elif rule == 'k2':
        return int((v >= t).sum()) >= 2, (float(s[1]) if s.size >= 2 else s[0])
    else:
        raise SystemExit('unknown rule %r' % rule)
    return bool(x >= t), float(x)


def is_cat(col):
    """`pos_primary` is slotted in the multi setting, so bare membership misses it."""
    return col in set(D.CATEGORICAL) or (col.endswith('_s1') and col[:-3] in set(D.CATEGORICAL))


def dataset(pos, setting):
    return pd.read_parquet(os.path.join(DPROOT, 'final', 'data',
                                        'DP_%s_%s.parquet' % (pos, setting)))


L('s02 -- aggregation rules x thresholds')
L('=' * 112)
L('')

rows, detail = [], []
for setting in ('single', 'multi'):
    for pos in D.POS:
        d = dataset(pos, setting)
        dev = d[d['split'] == 'development'].reset_index(drop=True)
        tgts = list(D.targets(pos, setting))
        sub = M[(M.setting == setting) & (M['pos'] == pos)]
        variables = sorted(sub.variable.unique())
        numeric = [v for v in variables if not is_cat(v)]
        #  the Pearson redundancy step operates on numeric columns; the approved procedure
        #  one-hot encodes surviving categoricals AFTER selection, so they bypass pruning here
        for t in THRESHOLDS:
            for rule in RULES:
                rel, ncrit, why = {}, {}, {}
                for v, g in sub.groupby('variable'):
                    passed, vals = [], {}
                    for mcol in ('abs_rho', 'eta'):
                        ok, x = aggregate(g[mcol].to_numpy(float), rule, t)
                        vals[mcol] = x
                        if ok:
                            passed.append(mcol)
                    rel[v] = bool(passed)
                    ncrit[v] = len(passed)
                    if passed:
                        gg = g.dropna(subset=['abs_rho']) if 'abs_rho' in passed else g
                        best = (gg.loc[gg.abs_rho.idxmax()] if 'abs_rho' in passed
                                and gg.abs_rho.notna().any()
                                else g.loc[g.eta.idxmax()] if g.eta.notna().any() else None)
                        why[v] = ('' if best is None else str(best.target))
                relevant = [v for v in variables if rel[v]]
                rel_num = [v for v in relevant if v in set(numeric)]
                alive, _dec = gsel.redundancy(dev, rel_num, ncrit, tgts)
                kept = sorted(set(alive) | {v for v in relevant if v not in set(numeric)})
                rows.append(dict(setting=setting, pos=pos, threshold=t, rule=rule,
                                 candidates=len(variables), relevant=len(relevant),
                                 selected=len(kept),
                                 raw=sum(1 for v in kept
                                         if CATMAP[(setting, pos, v)] == 'raw'),
                                 engineered=sum(1 for v in kept
                                                if CATMAP[(setting, pos, v)] == 'engineered'),
                                 historical=sum(1 for v in kept
                                                if CATMAP[(setting, pos, v)] == 'historical')))
                if abs(t - 0.050) < 1e-9:
                    for v in kept:
                        detail.append(dict(setting=setting, pos=pos, rule=rule, variable=v,
                                           category=CATMAP[(setting, pos, v)],
                                           justifying_target=why.get(v, '')))
        L('%-6s %-4s done (%d candidates)' % (setting, pos, len(variables)))
        del d, dev

R = pd.DataFrame(rows)
R.to_csv(os.path.join(SEL, 'evidence', 's02_sensitivity.csv'), index=False, encoding='utf-8')
pd.DataFrame(detail).to_csv(os.path.join(SEL, 'evidence', 's02_selected_at_050.csv'),
                            index=False, encoding='utf-8')

L('')
L('1. TOTALS BY RULE AND THRESHOLD (all eight datasets)')
L('')
L('   %-8s %9s %10s %10s %10s %9s %9s %11s'
  % ('rule', 'threshold', 'candidates', 'relevant', 'selected', 'raw', 'engineer', 'historical'))
for rule in RULES:
    for t in THRESHOLDS:
        s = R[(R.rule == rule) & (np.abs(R.threshold - t) < 1e-9)]
        L('   %-8s %9.3f %10d %10d %10d %9d %9d %11d'
          % (rule, t, s.candidates.sum(), s.relevant.sum(), s.selected.sum(),
             s.raw.sum(), s.engineered.sum(), s.historical.sum()))
    L('')

L('2. RETENTION RATE (selected / candidates)')
L('')
L('   %-8s %9s %9s %9s %9s' % ('rule', '0.100', '0.085', '0.070', '0.050'))
for rule in RULES:
    cells = []
    for t in THRESHOLDS:
        s = R[(R.rule == rule) & (np.abs(R.threshold - t) < 1e-9)]
        cells.append('%.1f%%' % (100 * s.selected.sum() / s.candidates.sum()))
    L('   %-8s %9s %9s %9s %9s' % (rule, *cells))
L('')
L('   market value, the approved objective, at 0.050: 452 / 878 = 51.5%')
L('')

L('3. RETENTION BY CATEGORY -- does the rule remove a block disproportionately?')
L('')
L('   %-8s %7s %22s %22s %22s'
  % ('rule', 'thresh', 'raw kept/total', 'engineered kept/total', 'historical kept/total'))
tot = {cat: int((C.category == cat).sum()) for cat in ('raw', 'engineered', 'historical')}
for rule in RULES:
    for t in THRESHOLDS:
        s = R[(R.rule == rule) & (np.abs(R.threshold - t) < 1e-9)]
        L('   %-8s %7.3f %12d/%-6d %5.1f%% %12d/%-6d %3.1f%% %12d/%-6d %3.1f%%'
          % (rule, t, s.raw.sum(), tot['raw'], 100 * s.raw.sum() / tot['raw'],
             s.engineered.sum(), tot['engineered'], 100 * s.engineered.sum() / tot['engineered'],
             s.historical.sum(), tot['historical'],
             100 * s.historical.sum() / tot['historical']))
    L('')

L('4. BY POSITION AND SETTING, at the adopted market-value threshold 0.050')
L('')
L('   %-8s %-8s %-5s %11s %10s %10s %8s'
  % ('rule', 'setting', 'pos', 'candidates', 'relevant', 'selected', 'rate'))
for rule in ('any', 'top2'):
    for setting in ('single', 'multi'):
        for pos in D.POS:
            s = R[(R.rule == rule) & (np.abs(R.threshold - 0.050) < 1e-9)
                  & (R.setting == setting) & (R['pos'] == pos)].iloc[0]
            L('   %-8s %-8s %-5s %11d %10d %10d %7.1f%%'
              % (rule, setting, pos, s.candidates, s.relevant, s.selected,
                 100 * s.selected / s.candidates))
    L('')

L('=' * 112)
io.open(os.path.join(SEL, 'evidence', '_s02.log'), 'w',
        encoding='utf-8').write('\n'.join(LOG) + '\n')
print('')
print('wrote selection/evidence/s02_sensitivity.csv, s02_selected_at_050.csv, _s02.log')
