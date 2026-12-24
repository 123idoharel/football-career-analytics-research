# -*- coding: utf-8 -*-
"""
g01b -- correct the correlation ratio for features whose grouping was wrong.

`g00_stats.feature_groups` originally grouped every numeric feature into deciles.  That is wrong
for a feature with few distinct values: it merges adjacent levels of an ordinal arbitrarily, and
where one value holds most of the mass `pd.qcut(..., duplicates='drop')` collapses to a SINGLE
bin, which returned NaN for features on which the correlation ratio is perfectly well defined.
Six variable-dataset pairs were affected that way -- `HC1` is binary, and the correlation ratio of
a binary feature is a two-group decomposition, not an undefined quantity.

This script recomputes `eta`, `eta2`, `eps2` and `bins` under the corrected grouping, for the
affected cells only, and patches `evidence/g01_measures.csv` in place.  `abs_rho`, `abs_partial`
and `dcor` do not depend on the grouping and are left exactly as measured.

A backup of the original file is written alongside as `g01_measures_decile_grouping.csv` so the
earlier figures remain inspectable.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import os
import shutil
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
from g00_stats import eta_corrected, feature_groups, BINS

EVID = os.path.join(SEL, 'evidence')
SRC = os.path.join(EVID, 'g01_measures.csv')
BAK = os.path.join(EVID, 'g01_measures_decile_grouping.csv')
if not os.path.isfile(BAK):
    shutil.copy(SRC, BAK)

MEAS = pd.read_csv(SRC)
MIN_N = 200
LINES, changed = [], []


def say(t=''):
    print(t)
    LINES.append(t)


say('g01b -- correlation ratio under the corrected feature grouping')
say('=' * 96)
say('')

idx = MEAS.set_index(['setting', 'pos', 'variable', 'horizon']).index
MEAS = MEAS.set_index(['setting', 'pos', 'variable', 'horizon'])

for setting in ('single', 'multi'):
    for pos in S.POS:
        d = pd.read_parquet(os.path.join(S.DATA, 'mv_%s_%s.parquet' % (pos, setting)))
        d = d[d.split == 'development'].reset_index(drop=True)
        reg = pd.read_csv(os.path.join(S.REG, 'REG_mv_%s_%s.csv' % (pos, setting)))
        for c in reg[reg.is_candidate_input].column:
            if c in M.CATEGORICAL:
                continue
            v = pd.to_numeric(d[c], errors='coerce')
            nd = int(v.nunique(dropna=True))
            #  only cells whose grouping could have changed: few distinct values, or a decile
            #  grouping that collapsed
            try:
                old = pd.qcut(v.dropna(), BINS, duplicates='drop').astype(str)
                old_groups = old.nunique()
            except (ValueError, IndexError):
                old_groups = 0
            if nd > BINS and old_groups >= 2:
                continue
            arr = v.to_numpy(float)
            for h in S.HORIZONS:
                y = d['y_%d' % h].to_numpy(float)
                ok = np.isfinite(arr) & np.isfinite(y)
                if ok.sum() < MIN_N:
                    continue
                g = feature_groups(arr[ok], False)
                eta, eta2, eps2, k = eta_corrected(g, y[ok]) if g is not None else (np.nan,) * 4
                key = (setting, pos, c, h)
                if key not in MEAS.index:
                    continue
                before = float(MEAS.loc[key, 'eta']) if np.isfinite(
                    MEAS.loc[key, 'eta']) else np.nan
                MEAS.loc[key, ['eta', 'eta2', 'eps2', 'bins']] = [eta, eta2, eps2, k]
                if not (np.isnan(before) and np.isnan(eta)) and (
                        np.isnan(before) != np.isnan(eta) or abs((before or 0) - (eta or 0)) > 1e-9):
                    changed.append(dict(setting=setting, pos=pos, variable=c, horizon=h,
                                        distinct_values=nd, old_groups=int(old_groups),
                                        new_groups=k, eta_before=before, eta_after=eta))
        del d

MEAS = MEAS.reset_index()
MEAS.to_csv(SRC, index=False, encoding='utf-8')
CH = pd.DataFrame(changed)
CH.to_csv(os.path.join(EVID, 'g01b_regrouping_changes.csv'), index=False, encoding='utf-8')

say('%d (dataset, variable, horizon) cells changed, over %d variable-dataset pairs.'
    % (len(CH), CH.groupby(['setting', 'pos', 'variable']).ngroups if len(CH) else 0))
say('')
if len(CH):
    say('Cells that were UNDEFINED and now have a value (the defect this corrects):')
    nn = CH[CH.eta_before.isna()]
    if len(nn):
        say(nn[['setting', 'pos', 'variable', 'distinct_values', 'old_groups', 'new_groups',
                'eta_after']].to_string(index=False, float_format=lambda v: '%.4f' % v))
    else:
        say('  none')
    say('')
    say('Cells whose value moved (grouping by distinct value rather than quantile):')
    mv = CH[~CH.eta_before.isna()]
    say('  %d cells | median |change| %.4f | max |change| %.4f'
        % (len(mv), (mv.eta_after - mv.eta_before).abs().median(),
           (mv.eta_after - mv.eta_before).abs().max()) if len(mv) else '  none')
    say('')
    say(mv.groupby('variable').apply(
        lambda g: pd.Series({'cells': len(g),
                             'median eta before': g.eta_before.median(),
                             'median eta after': g.eta_after.median()})).to_string(
        float_format=lambda v: '%.4f' % v) if len(mv) else '')
say('')
io.open(os.path.join(EVID, 'g01b_log.txt'), 'w', encoding='utf-8').write('\n'.join(LINES))
print('')
print('patched evidence/g01_measures.csv; original kept as g01_measures_decile_grouping.csv')
