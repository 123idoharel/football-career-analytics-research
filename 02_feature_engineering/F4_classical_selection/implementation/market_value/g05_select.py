# -*- coding: utf-8 -*-
"""
g05 -- apply the ADOPTED procedure and produce the eight final selected datasets.

Writes, under `final/selection/selected/`:
    data/      SEL_mv_<POS>_<setting>.parquet   metadata + identifiers + targets + selected vars
    registry/  SELREG_mv_<POS>_<setting>.csv    every candidate, its measures, its outcome
    inputs/    SELIN_mv_<POS>_<setting>.txt     the selected variable list, one per line
    decisions/ DEC_mv_<POS>_<setting>.csv       every redundancy pair and how it resolved
    encoding/  ENC_mv_<POS>_<setting>.csv       the one-hot plan for surviving categoricals
    SELECTION_SUMMARY.csv                       the counts table
    SELECTION_LOG.txt

The pre-selection datasets under `final/data/` are READ ONLY and are not modified.  Every
selection decision is derived from DEVELOPMENT rows; the test split is carried through untouched
and is never read into a statistic.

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
import gsel

EVID = os.path.join(SEL, 'evidence')
OUT = os.path.join(SEL, 'selected')
for sub in ('data', 'registry', 'inputs', 'decisions', 'encoding'):
    p = os.path.join(OUT, sub)
    if not os.path.isdir(p):
        os.makedirs(p)

MEAS = pd.read_csv(os.path.join(EVID, 'g01_measures.csv'))
TARGETS = ['y_%d' % h for h in S.HORIZONS]

#  The counts the review approved, verified rather than assumed.  One documented reconciliation:
#  see RECONCILIATION below and `evidence/g01b_log.txt`.
EXPECTED = {('GK', 'single'): 24, ('DEF', 'single'): 41, ('MID', 'single'): 39,
            ('FWD', 'single'): 44, ('GK', 'multi'): 46, ('DEF', 'multi'): 83,
            ('MID', 'multi'): 82, ('FWD', 'multi'): 92}

#  Differences from the approved counts that are EXPLAINED and accepted, keyed by dataset.
#  The approved counts were produced before `g01b_regroup.py` corrected a defect in how the
#  correlation ratio grouped features with few distinct values or a heavily concentrated
#  distribution.  Exactly one verdict changed as a result.
RECONCILIATION = {
    ('GK', 'single'): (
        '+1: `Back passes received as GK per 90`. 92% of development rows are zero, so the '
        'original decile grouping collapsed to a single bin and the correlation ratio was '
        'returned as UNDEFINED. Under the corrected grouping (distinct values when deciles '
        'collapse) eta = 0.0715, which passes; its Spearman is 0.0371, which does not. The '
        'feature is therefore retained on the correlation ratio alone. CAVEAT: with 92% of mass '
        'on one value the remaining groups are small, so this estimate is less stable than for a '
        'well-spread feature; the bias correction is applied but the review may prefer to exclude '
        'it and return to 451.'),
}

LINES = []


def say(t=''):
    print(t)
    LINES.append(t)


say('g05 -- applying the adopted selection procedure')
say('=' * 96)
say('')
say('  relevance   |Spearman rho| >= %.3f  OR  bias-corrected correlation ratio >= %.3f, '
    'at any horizon' % (gsel.THRESHOLD, gsel.THRESHOLD))
say('  redundancy  |Pearson r| >= %.2f, iterative, five-step retention on common rows'
    % gsel.REDUNDANCY)
say('  categorical levels with fewer than %d distinct players pooled before encoding'
    % gsel.MIN_PLAYERS)
say('')

rows, mismatch, reconciled, enc_total = [], [], [], 0
for setting in ('single', 'multi'):
    for pos in S.POS:
        nm = 'mv_%s_%s' % (pos, setting)
        src = pd.read_parquet(os.path.join(S.DATA, '%s.parquet' % nm))
        dev = src[src.split == 'development'].reset_index(drop=True)
        reg = pd.read_csv(os.path.join(S.REG, 'REG_%s.csv' % nm))
        cands = list(reg[reg.is_candidate_input].column)
        meas = MEAS[(MEAS.setting == setting) & (MEAS['pos'] == pos)]

        res = gsel.select(dev, cands, meas, TARGETS, categorical=M.CATEGORICAL,
                          id_col='pid', threshold=gsel.THRESHOLD)
        sel = res['selected']
        ncols, encdf = gsel.encoded_columns(sel, res['pooling'], M.CATEGORICAL)
        enc_total += ncols

        #  ---- registry: every candidate, its measures and its outcome
        rec = res['records'].merge(
            reg[['column', 'block', 'group', 'metric', 'operator']],
            left_on='variable', right_on='column', how='left').drop(columns=['column'])
        rec.insert(0, 'setting', setting)
        rec.insert(1, 'pos', pos)
        rec['is_selected'] = rec.outcome == 'SELECTED'
        rec.to_csv(os.path.join(OUT, 'registry', 'SELREG_%s.csv' % nm), index=False,
                   encoding='utf-8')

        #  ---- the selected variable list
        io.open(os.path.join(OUT, 'inputs', 'SELIN_%s.txt' % nm), 'w',
                encoding='utf-8').write('\n'.join(sel) + '\n')

        #  ---- the redundancy decision record
        dec = pd.DataFrame(res['decisions'])
        if len(dec):
            dec.insert(0, 'setting', setting)
            dec.insert(1, 'pos', pos)
        dec.to_csv(os.path.join(OUT, 'decisions', 'DEC_%s.csv' % nm), index=False,
                   encoding='utf-8')

        #  ---- the encoding plan
        pl = []
        for c, p in res['pooling'].items():
            for lvl, n in sorted(p['support'].items()):
                pl.append(dict(setting=setting, pos=pos, variable=c, level=lvl,
                               distinct_players=n,
                               pooled=lvl in set(p['pooled']),
                               variable_selected=c in sel))
        pd.DataFrame(pl).to_csv(os.path.join(OUT, 'encoding', 'ENC_%s.csv' % nm), index=False,
                                encoding='utf-8')

        #  ---- the dataset: metadata + identifiers + targets + SELECTED variables, both splits.
        #       Categoricals stay unexpanded: encoding is the next stage's step, and the plan
        #       above specifies it.  Nothing is normalised, imputed or scaled.
        meta = [c for c in src.columns
                if c not in set(reg[reg.is_candidate_input].column)]
        keep = meta + [c for c in src.columns if c in set(sel)]
        out = src[keep].copy()
        out.to_parquet(os.path.join(OUT, 'data', 'SEL_%s.parquet' % nm), index=False)

        exp = EXPECTED[(pos, setting)]
        ok = len(sel) == exp
        if not ok:
            note = RECONCILIATION.get((pos, setting))
            if note is None:
                mismatch.append('%s/%s selected %d, expected %d -- UNEXPLAINED'
                                % (setting, pos, len(sel), exp))
            else:
                reconciled.append('%s/%s selected %d against an approved %d. %s'
                                  % (setting, pos, len(sel), exp, note))
        rows.append(dict(
            setting=setting, pos=pos,
            candidates=len(cands), relevant=len(res['relevant']),
            removed_not_relevant=len(cands) - len(res['relevant']),
            removed_redundant=len(res['relevant']) - len(sel),
            selected_variables=len(sel), expected=exp, matches_expected=ok,
            encoded_columns=ncols,
            categoricals_selected=int(sum(1 for c in sel if c in M.CATEGORICAL)),
            rows_total=len(src), rows_development=len(dev),
            rows_test=int((src.split == 'test').sum()),
            columns_written=out.shape[1]))
        say('   %-6s %-4s  %3d candidates -> %3d relevant -> %3d selected (approved %3d %s)  '
            '| %3d encoded columns'
            % (setting, pos, len(cands), len(res['relevant']), len(sel), exp,
               'OK' if ok else ('RECONCILED' if (pos, setting) in RECONCILIATION
                                else 'UNEXPLAINED'), ncols))
        del src, dev, out

SUM = pd.DataFrame(rows)
SUM.to_csv(os.path.join(OUT, 'SELECTION_SUMMARY.csv'), index=False, encoding='utf-8')

say('')
say('TOTALS')
say('  selected variables      %d   (the review expected %d)'
    % (SUM.selected_variables.sum(), sum(EXPECTED.values())))
say('  encoded feature columns %d   (after one-hot expansion of surviving categoricals, '
    'reference level dropped)' % enc_total)
say('  categoricals selected   %d of 14 variable-dataset pairs' % SUM.categoricals_selected.sum())
say('')
say(SUM[['setting', 'pos', 'candidates', 'relevant', 'selected_variables', 'expected',
         'encoded_columns']].to_string(index=False))
say('')
if reconciled:
    say('DOCUMENTED RECONCILIATIONS against the approved counts:')
    for m in reconciled:
        say('  ' + m)
    say('')
if mismatch:
    say('UNEXPLAINED COUNT MISMATCHES:')
    for m in mismatch:
        say('  ' + m)
elif not reconciled:
    say('Every dataset matches the approved count exactly.')
else:
    say('Every other dataset matches the approved count exactly; no unexplained difference.')
say('')
io.open(os.path.join(OUT, 'SELECTION_LOG.txt'), 'w', encoding='utf-8').write('\n'.join(LINES))
if mismatch:
    sys.exit(1)
