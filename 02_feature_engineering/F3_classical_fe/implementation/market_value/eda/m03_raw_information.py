# -*- coding: utf-8 -*-
"""
m03 -- the raw information: coverage, distribution shape and the characteristics that constrain
what can be built from it.

Answers three questions for every approved candidate input, in every position:
  how much of it is actually observed; what shape it has; and where a construction built on it
  would lose rows.

Development rows only.  Nothing is imputed and nothing is normalised.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

L = M.Log('_m03.log')
L.head('m03  --  THE RAW INFORMATION')

# ---------------------------------------------------------------------------------------------
L.sec('1  COVERAGE AND SHAPE OF EVERY CANDIDATE INPUT')
# ---------------------------------------------------------------------------------------------
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for name in M.inputs(pos, 'single'):
        m = M.valid(d, name)
        r = dict(pos=pos, column=name, category=M.category_of(name),
                 coverage=round(float(m.mean()), 4), n_valid=int(m.sum()))
        if name in M.CATEGORICAL:
            v = d.loc[m, name].astype(str)
            r.update(kind='categorical', n_levels=int(v.nunique()),
                     top_level=v.value_counts().index[0] if len(v) else '',
                     top_share=round(float(v.value_counts(normalize=True).iloc[0]), 4)
                     if len(v) else np.nan)
        else:
            v = pd.to_numeric(d.loc[m, name], errors='coerce').dropna()
            s = M.describe(v)
            r.update(kind='numeric', n_levels=int(v.nunique()),
                     mean=s.get('mean'), median=s.get('median'), sd=s.get('sd'),
                     p01=s.get('p01'), p99=s.get('p99'),
                     zero_share=round(float(s.get('zero_share', np.nan)), 4),
                     skew=round(float(s.get('skew', np.nan)), 3))
            #  readability on a log scale: does log1p reduce the absolute skew?
            if len(v) > 50 and v.min() >= 0:
                sk0 = abs(float(pd.Series(v).skew()))
                sk1 = abs(float(pd.Series(np.log1p(v)).skew()))
                r['log_reduces_skew'] = bool(sk1 < sk0 - 0.1)
                r['skew_log'] = round(sk1, 3)
        rows.append(r)
RAW = pd.DataFrame(rows)
M.out('m03_inputs.csv', RAW)

L('  %d input-cells described (%d distinct columns across the four positions).'
  % (len(RAW), RAW.column.nunique()))
L('')
L('  Coverage summary by category (single-season development rows):')
cs = RAW.groupby('category').coverage.agg(['count', 'min', 'median', 'max']).round(4)
L(cs.to_string())

L('')
L('  Every input below complete coverage, by position:')
low = RAW[RAW.coverage < 0.999].sort_values(['pos', 'coverage'])
for pos in M.POS:
    sub = low[low.pos == pos]
    L('    %-4s %d of %d inputs incomplete' % (pos, len(sub), (RAW.pos == pos).sum()))
    for _, r in sub.head(14).iterrows():
        L('        %-48s %.4f   (%s)' % (r.column[:48], r.coverage, r.category))
    if len(sub) > 14:
        L('        ... %d more, all professional metrics' % (len(sub) - 14))

# ---------------------------------------------------------------------------------------------
L.sec('2  THE ECONOMIC INPUTS ARE NOT EQUALLY AVAILABLE')
# ---------------------------------------------------------------------------------------------
L('  This is the most consequential coverage fact in the objective. The season-END value is')
L('  complete; the season-START value is not. Any construction that uses both is defined only')
L('  on the intersection.')
L('')
ec = []
for pos in M.POS:
    d = M.load(pos, 'single')
    a = M.valid(d, 'mv_season_end_eur')
    b = M.valid(d, 'mv_season_start_eur')
    for h in M.HORIZONS:
        t = M.target_mask(d, h)
        ec.append(dict(pos=pos, horizon=h, rows_with_target=int(t.sum()),
                       end_only=round(float((a & t).mean()), 4),
                       both=round(float((a & b & t).mean()), 4),
                       lost_to_start=int((a & t & ~b).sum())))
EC = pd.DataFrame(ec)
M.out('m03_economic_overlap.csv', EC)
L(EC.to_string(index=False))

L('')
L('  Is the missing season-start value missing at random? Compared on what IS observed:')
for pos in M.POS:
    d = M.load(pos, 'single')
    b = M.valid(d, 'mv_season_start_eur')
    t = M.target_mask(d, 1)
    with_, without = (b & t), (~b & t)
    L('    %-4s log MV_end  observed-start %.3f  missing-start %.3f  | age %.1f vs %.1f  '
      '| mean y_1 %+.4f vs %+.4f'
      % (pos,
         np.log(d.loc[with_, 'mv_season_end_eur'].astype(float)).mean(),
         np.log(d.loc[without, 'mv_season_end_eur'].astype(float)).mean(),
         d.loc[with_, 'age'].mean(), d.loc[without, 'age'].mean(),
         d.loc[with_, 'y_1'].mean(), d.loc[without, 'y_1'].mean()))

# ---------------------------------------------------------------------------------------------
L.sec('3  ZERO-INFLATION AMONG THE PROFESSIONAL METRICS')
# ---------------------------------------------------------------------------------------------
L('  A metric that is zero for most of the population carries information in its indicator,')
L('  not in its magnitude. Counted here so that no ratio is later built on such a denominator.')
L('')
zi = RAW[(RAW.kind == 'numeric') & (RAW.category == 'professional')]
for pos in M.POS:
    sub = zi[zi.pos == pos].sort_values('zero_share', ascending=False)
    L('    %-4s metrics with >25%% zeros: %d of %d'
      % (pos, int((sub.zero_share > 0.25).sum()), len(sub)))
    for _, r in sub.head(6).iterrows():
        L('        %-52s %.3f zeros' % (r.column[:52], r.zero_share))

# ---------------------------------------------------------------------------------------------
L.sec('4  SKEW AND LOG READABILITY')
# ---------------------------------------------------------------------------------------------
sk = RAW[(RAW.kind == 'numeric')]
L('  Inputs whose absolute skew falls by more than 0.1 on a log1p scale: %d of %d numeric'
  % (int(sk.log_reduces_skew.fillna(False).sum()), len(sk)))
L('  Reported as a readability property of the data. NO transform is applied anywhere in this')
L('  EDA, and a transform of a raw input is not a feature proposal.')
L('')
worst = sk.sort_values('skew', ascending=False).head(12)
L('  The most skewed inputs:')
for _, r in worst.iterrows():
    #  r.skew would resolve to the Series method, not the column
    L('    %-4s %-46s skew %8.2f  -> log1p %6.2f' %
      (r['pos'], r['column'][:46], r['skew'],
       r['skew_log'] if pd.notna(r['skew_log']) else float('nan')))

# ---------------------------------------------------------------------------------------------
L.sec('5  THE CATEGORICAL INPUTS')
# ---------------------------------------------------------------------------------------------
for pos in M.POS:
    d = M.load(pos, 'single')
    for name in ['foot', 'pos_primary']:
        if name not in d.columns:
            continue
        m = M.valid(d, name)
        v = d.loc[m, name].astype(str)
        role = 'candidate' if (name in M.inputs(pos, 'single')) else 'supporting'
        L('  %-4s %-12s [%s] coverage %.4f · %d levels' % (pos, name, role, m.mean(), v.nunique()))
        vc = v.value_counts()
        L('        ' + ' · '.join('%s %d' % (k, n) for k, n in vc.head(8).items()))
        small = int((vc < 10).sum())
        if small:
            L('        %d levels with fewer than 10 observations' % small)

# ---------------------------------------------------------------------------------------------
L.sec('6  EXPOSURE AND CONTEXT')
# ---------------------------------------------------------------------------------------------
ex = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for name in M.EXPOSURE + M.CONTEXT + M.AGE + M.INJURY:
        v = pd.to_numeric(d[name], errors='coerce')
        ex.append(dict(pos=pos, column=name, coverage=round(float(v.notna().mean()), 4),
                       median=float(np.nanmedian(v)),
                       p05=float(np.nanquantile(v, 0.05)),
                       p95=float(np.nanquantile(v, 0.95)),
                       zero_share=round(float((v == 0).mean()), 4),
                       n_levels=int(v.nunique())))
EX = pd.DataFrame(ex)
M.out('m03_exposure_context.csv', EX)
L(EX.to_string(index=False))

L('')
L('  League tier distribution (share of development rows):')
for pos in M.POS:
    d = M.load(pos, 'single')
    t = d.tier.value_counts(normalize=True).sort_index()
    L('    %-4s %s' % (pos, ' · '.join('t%d %.3f' % (k, v) for k, v in t.items())))
L('')
L('  Club tier distribution:')
for pos in M.POS:
    d = M.load(pos, 'single')
    t = d.club_tier.value_counts(normalize=True).sort_index()
    L('    %-4s coverage %.4f · %s' % (pos, d.club_tier.notna().mean(),
                                       ' · '.join('%d:%.3f' % (k, v) for k, v in t.items())))

L('')
L('=' * 104)
L('   m03 complete')
L('=' * 104)
L.save()
