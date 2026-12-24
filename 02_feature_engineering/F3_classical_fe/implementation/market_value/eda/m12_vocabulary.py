# -*- coding: utf-8 -*-
"""
m12 -- the professional vocabulary, organised into families and measured against the objective.

The first round measured every input marginally.  This one asks the question that matters for a
value-CHANGE target and that the first round did not ask:

    which performance characteristics are associated with future value growth BEYOND what the
    player's age and current valuation already say?

Age and the current valuation are the two largest descriptors in the objective, and both are
candidate inputs, so a metric whose association disappears once they are held fixed adds nothing
a model could not already get.  The partial association is therefore reported beside the marginal
one for every professional metric, in every cell, at every horizon.

Development rows only.  Nothing is fitted for prediction, nothing is selected.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X

LOG = M.Log('_m12.log')

# ---------------------------------------------------------------------------------------------
#  the families.  Every professional metric of every cell belongs to exactly one; the mapping is
#  by name and is asserted complete below, so a metric cannot be silently left out.
# ---------------------------------------------------------------------------------------------
from _x import FAMILY, OF_FAMILY, partial_rho


LOG.head('1  EVERY PROFESSIONAL METRIC IS IN EXACTLY ONE FAMILY')
missing, dupes = set(), []
seen = set()
for f, ms in FAMILY.items():
    for m in ms:
        if m in seen:
            dupes.append(m)
        seen.add(m)
for pos in M.POS:
    for c in M.metrics(pos, 'single'):
        if c not in OF_FAMILY:
            missing.add(c)
LOG('  families: %d   metrics mapped: %d   duplicated: %s   unmapped: %s'
    % (len(FAMILY), len(seen), dupes or 'none', sorted(missing) or 'none'))
if missing or dupes:
    raise SystemExit('family map incomplete')

# ---------------------------------------------------------------------------------------------
LOG.head('2  MARGINAL AND PARTIAL ASSOCIATION, EVERY METRIC x POSITION x HORIZON')
# ---------------------------------------------------------------------------------------------
LOG("""
  partial_age_value   = Spearman with the target after removing age AND log(current valuation),
                        both in rank space.  This is the quantity that says whether a metric
                        carries information the market has not already priced.
  shrink              = |partial| / |marginal|.  Near 1: the association is its own.  Near 0: it
                        was age or price all along.
""")
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    age = np.where(M.valid(d, 'age').to_numpy(), d['age'].to_numpy(float), np.nan)
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)
    mins = np.where(M.valid(d, 'minutes').to_numpy(), d['minutes'].to_numpy(float), np.nan)
    for col in M.metrics(pos, 'single'):
        ok_col = M.valid(d, col).to_numpy()
        x = np.where(ok_col, d[col].to_numpy(float), np.nan)
        for h in M.HORIZONS:
            t = M.target_mask(d, h).to_numpy()
            y = d['y_%d' % h].to_numpy(float)
            m = t & ok_col
            if m.sum() < 200:
                continue
            marg = M.spearman(x[m], y[m])
            pav = partial_rho(x[m], y[m], [age[m], lv[m]])
            rows.append(dict(
                pos=pos, column=col, family=OF_FAMILY[col], horizon=h, n=int(m.sum()),
                coverage=float(ok_col[t].mean()),
                rho=marg, abs_rho=abs(marg),
                rho_partial_age=partial_rho(x[m], y[m], [age[m]]),
                rho_partial_value=partial_rho(x[m], y[m], [lv[m]]),
                rho_partial_age_value=pav, abs_partial=abs(pav),
                shrink=abs(pav) / abs(marg) if abs(marg) > 1e-9 else np.nan,
                rho_with_age=M.spearman(x[m], age[m]),
                rho_with_value=M.spearman(x[m], lv[m]),
                rho_with_minutes=M.spearman(x[m], mins[m]),
                tie_mass=X.tie_mass(x[m])))
V = pd.DataFrame(rows)
M.out('m12_metric_association.csv', V)
LOG('  %d metric x position x horizon cells measured' % len(V))

LOG('')
LOG('  BY FAMILY, at +1y -- median |marginal| against median |partial on age and value|:')
h1 = V[V.horizon == 1]
tab = h1.groupby(['family', 'pos']).agg(
    n=('column', 'size'), marg=('abs_rho', 'median'), part=('abs_partial', 'median'),
    shrink=('shrink', 'median')).reset_index()
LOG(tab.pivot_table(index='family', columns='pos', values=['marg', 'part']).to_string(
    float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  shrink (|partial| / |marginal|), median by family:')
LOG(tab.pivot_table(index='family', columns='pos',
                    values='shrink').to_string(float_format=lambda v: '%.3f' % v))

# ---------------------------------------------------------------------------------------------
LOG.head('3  WHAT SURVIVES AGE AND PRICE')
# ---------------------------------------------------------------------------------------------
NULL = pd.read_csv(os.path.join(M.EVID, 'm04_null.csv'))
for pos in M.POS:
    thr = float(NULL[(NULL.pos == pos) & (NULL.horizon == 1)].null_p95.iloc[0])
    s = h1[(h1.pos == pos)].copy()
    keep = s[s.abs_partial > thr].sort_values('abs_partial', ascending=False)
    LOG('')
    LOG('  %s -- null |rho| p95 = %.4f ; %d of %d metrics clear it on the PARTIAL association'
        % (pos, thr, len(keep), len(s)))
    for _, r in keep.head(14).iterrows():
        LOG('      %-40s %-13s marg %+.4f  partial %+.4f  shrink %.2f  cov %.3f'
            % (r['column'][:40], r['family'], r['rho'], r['rho_partial_age_value'],
               r['shrink'], r['coverage']))

# ---------------------------------------------------------------------------------------------
LOG.head('4  DIRECTION STABILITY AND HORIZON BEHAVIOUR OF THE SURVIVORS')
# ---------------------------------------------------------------------------------------------
piv = V.pivot_table(index=['pos', 'column', 'family'], columns='horizon',
                    values='rho_partial_age_value').reset_index()
piv.columns = ['pos', 'column', 'family', 'p1', 'p2', 'p3']
piv['same_sign'] = (np.sign(piv.p1) == np.sign(piv.p2)) & (np.sign(piv.p2) == np.sign(piv.p3))
piv['grows'] = piv.p3.abs() > piv.p1.abs()
M.out('m12_horizon.csv', piv)
strong = piv[piv.p1.abs() > 0.03]
LOG('  among the %d cells with |partial| > 0.03 at +1y, %d keep the same sign at all three'
    % (len(strong), int(strong.same_sign.sum())))
LOG('  horizons (%.3f), and %d of those grow in magnitude by +3y (%.3f).'
    % (strong.same_sign.mean(), int(strong[strong.same_sign].grows.sum()),
       strong[strong.same_sign].grows.mean()))

# ---------------------------------------------------------------------------------------------
LOG.head('5  DO PER-STRATUM MEDIANS OF PERFORMANCE VARY ENOUGH TO RESIDUALISE?')
# ---------------------------------------------------------------------------------------------
LOG("""
  A6 failed in the first round because the median valuation per age barely moves, so subtracting
  it returned the valuation.  Before proposing any within-stratum residual of a PERFORMANCE
  metric, the same question is asked of it: how much of the metric's spread does the stratum
  median actually account for?  Reported as the ratio of the between-stratum spread of the median
  to the overall spread.  A ratio near zero means a residual would be the metric again.
""")
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    age = d['age'].astype('Float64')
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = pd.Series(np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)),
                            np.nan), index=d.index)
    vdec = pd.qcut(lv, 10, duplicates='drop', labels=False)
    for col in M.metrics(pos, 'single'):
        x = pd.Series(np.where(M.valid(d, col).to_numpy(), d[col].to_numpy(float), np.nan),
                      index=d.index)
        sd = float(x.std())
        if not np.isfinite(sd) or sd <= 0:
            continue
        for sname, key in [('age', age), ('value decile', vdec)]:
            med = x.groupby(key, observed=True).median()
            cnt = x.groupby(key, observed=True).size()
            med = med[cnt >= 50]
            if len(med) < 3:
                continue
            rows.append(dict(pos=pos, column=col, family=OF_FAMILY[col], stratum=sname,
                             strata=len(med), sd_of_median=float(med.std()), sd_overall=sd,
                             ratio=float(med.std() / sd)))
S = pd.DataFrame(rows)
M.out('m12_stratum_spread.csv', S)
LOG(S.groupby(['stratum', 'pos']).ratio.describe()[['25%', '50%', '75%', 'max']].to_string(
    float_format=lambda v: '%.3f' % v))
LOG('')
LOG('  the metrics whose AGE median moves most (a residual would be meaningful):')
for _, r in S[S.stratum == 'age'].sort_values('ratio', ascending=False).head(10).iterrows():
    LOG('      %-4s %-42s ratio %.3f over %d age groups' % (r['pos'], r['column'][:42],
                                                            r['ratio'], r['strata']))
LOG('')
LOG('  the metrics whose VALUE-DECILE median moves most:')
for _, r in S[S.stratum == 'value decile'].sort_values('ratio', ascending=False).head(10).iterrows():
    LOG('      %-4s %-42s ratio %.3f' % (r['pos'], r['column'][:42], r['ratio']))

LOG('')
LOG('m12 complete')
LOG.save()
