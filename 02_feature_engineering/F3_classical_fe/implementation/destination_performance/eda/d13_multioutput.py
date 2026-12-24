# -*- coding: utf-8 -*-
"""
d13 -- the multi-output summary, for every construction measured in any round.

Career classification has one target.  This objective has six (GK) or ten (outfield), and a
construction can be strongly informative about two of them and inert on the rest.  Summarising
such a construction by the median absolute association across the whole target vector
systematically understates it -- the median is, by definition, insensitive to the tail where a
specialised feature does its work.

For each (construction, position) this computes, from the measurements already on disk:

    pos2_rho / pos2_partial     the two strongest POSITIVE associations on DISTINCT targets,
                                with their target names and signed values, and their mean
    median_abs / mean_abs       the median and the mean absolute association over the COMPLETE
                                target vector
    neg1                        the strongest negative association, for interpretation
    n_pos                       how many positive associations exist at all

`mean_abs` is reported alongside `median_abs` deliberately: the mean is sensitive to a strong
minority of targets and the median is not, so the GAP BETWEEN THEM is itself the specialisation
diagnostic, and it needs no weights, thresholds or tuning to read.

No threshold is applied here and nothing is selected.  This is a reporting change.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d13')
L('d13 -- multi-output summary of every measured construction')
L('=' * 124)
L('')

#  ---- gather every per-target measurement on disk -------------------------------------------
frames = []
for fn, col in [('d04_constructions.csv', 'construction'),
                ('d05_context.csv', 'construction'),
                ('d06_outfield.csv', 'predictor'),
                ('d06_position.csv', 'predictor'),
                ('d08_round2.csv', 'construction')]:
    f = pd.read_csv(D.out(fn))
    f = f.rename(columns={col: 'construction'})
    f['round'] = '1' if fn.startswith(('d04', 'd05', 'd06')) else '2'
    frames.append(f[['pos', 'target', 'construction', 'rho', 'partial_rho', 'round']])

nb = pd.read_csv(D.out('d12b_norm_combined.csv'))
nb['construction'] = '5 destination-league positional norm'
nb['round'] = '3'
frames.append(nb[['pos', 'target', 'construction', 'rho', 'partial_rho', 'round']])

M = pd.concat(frames, ignore_index=True)
#  The composites B1-B3 are written by BOTH d06 files, so the concatenation holds 80 duplicated
#  (construction, pos, target) rows.  Left in, `nlargest(2)` returns the same target twice and the
#  "two strongest DISTINCT targets" the review asked for would be a single target double-counted.
M = M.drop_duplicates(subset=['construction', 'pos', 'target'])
#  diagnostic reference rows from d06, not constructions
M = M[~M.construction.str.startswith(('-- raw source value', 'source ', 'destination club tier'))]

DUP = pd.read_csv(D.out('d08_duplication.csv'))
DUP = DUP[DUP.kind == 'max vs candidate inputs'].set_index(['construction', 'pos'])


def summarise(g):
    """The multi-output profile of one construction at one position."""
    out = {'n_targets': len(g)}
    for tag, col in [('rho', 'rho'), ('partial', 'partial_rho')]:
        v = g[['target', col]].dropna()
        #  distinct targets, enforced rather than assumed
        pos_ = (v[v[col] > 0].sort_values(col, ascending=False)
                .drop_duplicates(subset=['target']).head(2))
        out['n_pos_' + tag] = int((v[col] > 0).sum())
        for k in (1, 2):
            if len(pos_) >= k:
                out['%s_t%d' % (tag, k)] = pos_.iloc[k - 1]['target']
                out['%s_v%d' % (tag, k)] = float(pos_.iloc[k - 1][col])
            else:
                out['%s_t%d' % (tag, k)] = ''
                out['%s_v%d' % (tag, k)] = np.nan
        out['%s_pos2_mean' % tag] = (float(pos_[col].head(2).mean())
                                     if len(pos_) else np.nan)
        out['%s_median_abs' % tag] = float(v[col].abs().median()) if len(v) else np.nan
        out['%s_mean_abs' % tag] = float(v[col].abs().mean()) if len(v) else np.nan
        neg = v[v[col] < 0].nsmallest(1, col)
        out['%s_neg_t' % tag] = neg.iloc[0]['target'] if len(neg) else ''
        out['%s_neg_v' % tag] = float(neg.iloc[0][col]) if len(neg) else np.nan
    return pd.Series(out)


S = M.groupby(['construction', 'pos']).apply(summarise).reset_index()
S['max_dup'] = [DUP.pearson.get((c, p), np.nan) for c, p in zip(S.construction, S['pos'])]
S['dup_col'] = [DUP.other.get((c, p), '') for c, p in zip(S.construction, S['pos'])]
#  the balanced reporting summary: equal weight on peak and breadth, because equal weight is
#  the only choice that introduces no tuning
S['balanced_partial'] = (S.partial_pos2_mean + S.partial_median_abs) / 2.0
S['specialisation'] = S.partial_mean_abs - S.partial_median_abs
S.to_csv(D.out('d13_multioutput.csv'), index=False, encoding='utf-8')

L('%d (construction, position) profiles over %d constructions.'
  % (len(S), S.construction.nunique()))
L('')

L('1. CONSTRUCTIONS WITH FEWER THAN TWO POSITIVE PARTIAL ASSOCIATIONS')
L('')
few = S[S.n_pos_partial < 2]
if len(few):
    L('   %-46s %-5s %10s %10s' % ('construction', 'pos', 'n_pos', 'n_targets'))
    for _, r in few.iterrows():
        L('   %-46s %-5s %10d %10d'
          % (r.construction[:46], r['pos'], r.n_pos_partial, r.n_targets))
else:
    L('   none -- every construction has at least two positive partial associations')
L('')

L('2. THE SPECIALISATION DIAGNOSTIC -- where mean exceeds median most')
L('')
L('   A large gap means the construction is informative about a MINORITY of targets. These are')
L('   the constructions a median-based reading understates.')
L('')
L('   %-46s %-5s %9s %9s %9s %9s' % ('construction', 'pos', 'peak2', 'median', 'mean', 'gap'))
for _, r in S.nlargest(18, 'specialisation').iterrows():
    L('   %-46s %-5s %9.4f %9.4f %9.4f %9.4f'
      % (r.construction[:46], r['pos'], r.partial_pos2_mean, r.partial_median_abs,
         r.partial_mean_abs, r.specialisation))
L('')

L('3. REJECTED CANDIDATES WITH THE STRONGEST TARGET-SPECIFIC EVIDENCE')
L('')
KEEP = ['E1 destination norm', 'E2 league tier change', 'E3 club tier change',
        'R1 minutes per match', 'M2 valuation vs destination league',
        'B2 defensive action volume', 'B3 possession involvement',
        'EC1 within-season valuation change', 'PR12 shot quality (xG per shot)',
        'PR18 progressive share of passing', 'PR15 progressive-run share of progression',
        'PR10 goals and assists per 90', 'PR11 expected involvement per 90',
        '5 destination-league positional norm']
REJ = S[~S.construction.isin(KEEP)].copy()
L('   %-46s %-5s %9s %9s %9s %8s' % ('construction', 'pos', 'peak2', 'median', 'balanced',
                                     'max_dup'))
for _, r in REJ.nlargest(22, 'partial_pos2_mean').iterrows():
    L('   %-46s %-5s %9.4f %9.4f %9.4f %8s'
      % (r.construction[:46], r['pos'], r.partial_pos2_mean, r.partial_median_abs,
         r.balanced_partial,
         ('%.3f' % r.max_dup) if np.isfinite(r.max_dup) else '-'))
L('')

L('4. THE APPROVED SET UNDER BOTH READINGS')
L('')
L('   %-46s %-5s %9s %9s %9s   %s' % ('construction', 'pos', 'peak2', 'median', 'balanced',
                                      'two strongest positive partials'))
for c in KEEP:
    for pos in D.POS:
        r = S[(S.construction == c) & (S['pos'] == pos)]
        if not len(r):
            continue
        r = r.iloc[0]
        if not np.isfinite(r.partial_pos2_mean):
            continue
        L('   %-46s %-5s %9.4f %9.4f %9.4f   %s %+.4f; %s %+.4f'
          % (c[:46], pos, r.partial_pos2_mean, r.partial_median_abs, r.balanced_partial,
             str(r.partial_t1)[:26], r.partial_v1, str(r.partial_t2)[:26], r.partial_v2))
L('')

L('=' * 124)
L('d13 complete.')
L.save()
print('')
print('wrote out/d13_multioutput.csv and _d13.log')
print('%d profiles, %d constructions' % (len(S), S.construction.nunique()))
