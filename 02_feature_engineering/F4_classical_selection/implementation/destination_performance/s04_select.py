# -*- coding: utf-8 -*-
"""
s04 -- apply the APPROVED selection methodology and write the final deliverables.

    relevance : |Spearman| >= 0.100  OR  bias-corrected correlation ratio >= 0.100,
                for AT LEAST ONE destination-performance target  (the `any` rule)
    redundancy: Pearson |r| >= 0.90, the established five-step retention rule
    categorical: the established procedure, unchanged

The procedure is `gsel.select` imported from the market-value objective -- the same function that
produced that objective's approved selection. Only the threshold and the measures frame differ.

`select_pool()` is the reusable entry point: it takes any candidate list and measures frame over
the same rows, so a hybrid feature pool can be selected by the identical procedure without
copying this logic.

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

THRESHOLD = 0.100               # APPROVED 2026-12-24
REDUNDANCY = gsel.REDUNDANCY    # 0.90, unchanged
SETTINGS = ('single', 'multi')

for sub in ('evidence', 'selected', 'data'):
    p = os.path.join(SEL, sub)
    if not os.path.isdir(p):
        os.makedirs(p)

M = pd.read_csv(os.path.join(SEL, 'evidence', 's01_measures.csv'))
C = pd.read_csv(os.path.join(SEL, 'evidence', 's01_categories.csv'))
CATMAP = {(r.setting, r['pos'], r.variable): r.category for _, r in C.iterrows()}

LOG = []


def L(s=''):
    LOG.append(s)
    print(s)


def is_cat(col):
    """`pos_primary` is slotted in the multi setting, so bare membership misses it."""
    return col in set(D.CATEGORICAL) or (col.endswith('_s1') and col[:-3] in set(D.CATEGORICAL))


def candidates(pos, setting):
    f = os.path.join(DPROOT, 'final', 'inputs', '%s_%s_inputs.txt' % (pos, setting))
    return [c for c in io.open(f, encoding='utf-8').read().split('\n') if c]


def dataset(pos, setting):
    return pd.read_parquet(os.path.join(DPROOT, 'final', 'data',
                                        'DP_%s_%s.parquet' % (pos, setting)))


def select_pool(dev, cand, measures, target_cols, threshold=THRESHOLD):
    """The reusable entry point. `measures` holds one row per (variable, target) with `abs_rho`
    and `eta`; `dev` must be development rows only. Returns `gsel.select`'s result dict."""
    return gsel.select(dev, cand, measures, target_cols,
                       categorical=[c for c in cand if is_cat(c)], id_col='pid',
                       threshold=threshold)


L('s04 -- applying the APPROVED selection methodology')
L('=' * 112)
L('')
L('   relevance : |Spearman| >= %.3f  OR  bias-corrected correlation ratio >= %.3f, on ANY target'
  % (THRESHOLD, THRESHOLD))
L('   redundancy: Pearson |r| >= %.2f, the established five-step rule' % REDUNDANCY)
L('   procedure : gsel.select, imported from %s' % MVSEL)
L('')

summary, records, decisions, relevance, encmap, pooling_out = [], [], [], [], [], []
for setting in SETTINGS:
    for pos in D.POS:
        d = dataset(pos, setting)
        dev = d[d['split'] == 'development'].reset_index(drop=True)
        cand = candidates(pos, setting)
        tgts = list(D.targets(pos, setting))
        meas = M[(M.setting == setting) & (M['pos'] == pos)][['variable', 'abs_rho', 'eta']]

        res = select_pool(dev, cand, meas, tgts)
        sel = [c for c in cand if c in set(res['selected'])]       # keep the candidate order
        cats_sel = [c for c in sel if is_cat(c)]
        nenc, encdet = gsel.encoded_columns(sel, res['pooling'],
                                            categorical=[c for c in cand if is_cat(c)])

        #  --- the final selected dataset: identifiers, split, targets, selected features --------
        keep_id = [c for c in ('obs_id', 'pid', 'player_name', 'season_d', 'comp_d', 'club_key_d',
                               'club_key_s', 'transfer_cutoff', 'depth', 'n_obs_seasons', 'split')
                   if c in d.columns]
        out = d[keep_id + tgts + sel].copy()
        out.to_parquet(os.path.join(SEL, 'data', 'DPSEL_%s_%s.parquet' % (pos, setting)),
                       index=False)
        io.open(os.path.join(SEL, 'selected', '%s_%s_selected.txt' % (pos, setting)), 'w',
                encoding='utf-8').write('\n'.join(sel) + '\n')

        r = res['records'].copy()
        r.insert(0, 'setting', setting)
        r.insert(0, 'pos', pos)
        r['category'] = [CATMAP[(setting, pos, v)] for v in r.variable]
        records.append(r)
        rel = res['relevance'].reset_index()
        rel.insert(0, 'setting', setting)
        rel.insert(0, 'pos', pos)
        relevance.append(rel)
        if res['decisions']:
            dd = pd.DataFrame(res['decisions'])
            dd.insert(0, 'setting', setting)
            dd.insert(0, 'pos', pos)
            decisions.append(dd)
        if len(encdet):
            ed = encdet.copy()
            ed.insert(0, 'setting', setting)
            ed.insert(0, 'pos', pos)
            encmap.append(ed)
        for v, plan in res['pooling'].items():
            pooling_out.append(dict(pos=pos, setting=setting, variable=v,
                                    kept_levels=' | '.join(map(str, plan['kept'])),
                                    pooled_levels=' | '.join(map(str, plan['pooled'])),
                                    n_kept=len(plan['kept']), n_pooled=len(plan['pooled'])))

        cat_n = {k: sum(1 for v in sel if CATMAP[(setting, pos, v)] == k)
                 for k in ('raw', 'engineered', 'historical')}
        summary.append(dict(pos=pos, setting=setting, rows=len(d),
                            development=len(dev), test=int((d['split'] == 'test').sum()),
                            candidates=len(cand), relevant=len(res['relevant']),
                            selected=len(sel), encoded_columns=nenc,
                            categorical_selected=len(cats_sel), targets=len(tgts), **cat_n))
        L('%-6s %-4s  %4d candidates -> %4d relevant -> %4d selected  (%d raw / %d eng / %d hist)'
          '  -> %d model-ready columns'
          % (setting, pos, len(cand), len(res['relevant']), len(sel), cat_n['raw'],
             cat_n['engineered'], cat_n['historical'], nenc))
        del d, dev, out

S = pd.DataFrame(summary)
REC = pd.concat(records, ignore_index=True)
REL = pd.concat(relevance, ignore_index=True)
DEC = pd.concat(decisions, ignore_index=True) if decisions else pd.DataFrame()
ENC = pd.concat(encmap, ignore_index=True) if encmap else pd.DataFrame()
POOL = pd.DataFrame(pooling_out)

S.to_csv(os.path.join(SEL, 'selected', 'SELECTION_SUMMARY.csv'), index=False, encoding='utf-8')
REC.to_csv(os.path.join(SEL, 'selected', 'SELECTION_REGISTRY.csv'), index=False, encoding='utf-8')
REL.to_csv(os.path.join(SEL, 'evidence', 's04_relevance.csv'), index=False, encoding='utf-8')
DEC.to_csv(os.path.join(SEL, 'evidence', 's04_redundancy_decisions.csv'), index=False,
           encoding='utf-8')
ENC.to_csv(os.path.join(SEL, 'selected', 'ENCODING.csv'), index=False, encoding='utf-8')
POOL.to_csv(os.path.join(SEL, 'selected', 'CATEGORICAL_POOLING.csv'), index=False,
            encoding='utf-8')

L('')
L('TOTAL  %d candidates -> %d relevant -> %d selected -> %d model-ready columns'
  % (S.candidates.sum(), S.relevant.sum(), S.selected.sum(), S.encoded_columns.sum()))
L('')
L('Retention by category:')
L('')
L('   %-14s %10s %10s %10s' % ('category', 'candidates', 'selected', 'retained'))
for cat in ('raw', 'engineered', 'historical'):
    tot = int((C.category == cat).sum())
    got = int(S[cat].sum())
    L('   %-14s %10d %10d %9.1f%%' % (cat, tot, got, 100 * got / tot))
L('   %-14s %10d %10d %9.1f%%'
  % ('ALL', S.candidates.sum(), S.selected.sum(), 100 * S.selected.sum() / S.candidates.sum()))
L('')
L('Why features were removed:')
L('')
for k, v in REC.outcome.value_counts().items():
    L('   %-28s %4d' % (k, v))
L('')
if len(DEC):
    L('Redundancy decisions resolved at each step of the five-step rule:')
    L('')
    for k, v in DEC.resolved_by.value_counts().sort_index().items():
        L('   step %d  %4d' % (k, v))
L('')
L('Categorical variables selected, and their encoding:')
L('')
if len(ENC):
    for _, r in ENC.iterrows():
        L('   %-6s %-5s %-18s %d levels -> %d columns'
          % (r.setting, r['pos'], r.variable, r.levels, r.columns))
L('')
L('=' * 112)
io.open(os.path.join(SEL, 'evidence', '_s04.log'), 'w',
        encoding='utf-8').write('\n'.join(LOG) + '\n')
print('')
print('wrote selection/data/DPSEL_*.parquet, selected/* and evidence/s04_*.csv')
