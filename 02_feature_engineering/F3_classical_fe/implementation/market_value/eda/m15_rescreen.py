# -*- coding: utf-8 -*-
"""
m15 -- re-screen every ROUND-ONE candidate against the whole approved vocabulary.

`D10` passed round one's duplication test and turned out to be the vendor's `Prevented goals per
90` to three decimals (m11 section 4).  The test it passed compares a candidate only against its
own components, so a duplicate of some OTHER approved input is invisible to it.  That failure mode
applies to all 27 round-one candidates equally, so all 27 are re-screened here rather than only
the one the review happened to question.

Development rows only.  Nothing is fitted, nothing is selected.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
import _cand as CD

LOG = M.Log('_m15.log')
PROPOSED = ['A1', 'A2', 'A5', 'B1', 'C1', 'C2', 'D2', 'D3', 'D5', 'D7', 'D10', 'E4']
BYID = {c['id']: c for c in CD.CANDIDATES}


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), d[c].to_numpy(float), np.nan)


LOG.head('1  NEAREST APPROVED INPUT OVER THE WHOLE CELL VOCABULARY')
LOG("""
  For each candidate x position, the approved input with the largest |Spearman| against the
  candidate, and the EXACT share of player pairs the two order differently.  A candidate that
  reorders almost nothing against an approved input is that input.  Categorical inputs are out of
  scope for an ordering comparison and are excluded.
""")
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    vocab = [c for c in M.inputs(pos, 'single')
             if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
    vals = {c: col(d, c) for c in vocab}
    for cand in CD.CANDIDATES:
        if not CD.applicable(cand, pos):
            continue
        x = CD.build(d, pos, cand).to_numpy(float)
        ok = np.isfinite(x)
        if ok.sum() < 200:
            continue
        comps = set(cand.get('comp', []))
        best, brho = None, 0.0
        for c, cv in vals.items():
            r = M.spearman(x[ok], cv[ok])
            if np.isfinite(r) and abs(r) > abs(brho):
                best, brho = c, r
        disc = X.discordant_exact(x[ok], vals[best][ok])[0] if best else np.nan
        rows.append(dict(pos=pos, id=cand['id'], proposed=cand['id'] in PROPOSED,
                         nearest_input=best, rho_nearest=brho, discordant=disc,
                         declared_component=best in comps, n=int(ok.sum())))
    LOG('  %-4s done' % pos)

R = pd.DataFrame(rows)
M.out('m15_rescreen.csv', R)

LOG('')
LOG('  %d candidate-cells screened; %d of them are proposals.'
    % (len(R), int(R.proposed.sum())))
LOG('')
LOG('  every cell reordering under 5%% of pairs against an approved input:')
hits = R[R.discordant < 0.05].sort_values('discordant')
for _, r in hits.iterrows():
    LOG('    %-4s %-4s %s ~ %-38s rho %+.4f  reorders %.4f  %s'
        % (r['pos'], r['id'], 'PROPOSED' if r['proposed'] else '        ',
           str(r['nearest_input'])[:38], r['rho_nearest'], r['discordant'],
           'own component' if r['declared_component'] else '** NOT A COMPONENT **'))
LOG('')
undeclared = hits[(~hits.declared_component) & hits.proposed]
LOG('  of those, %d are PROPOSED candidates duplicating an input they did NOT declare:'
    % len(undeclared))
for _, r in undeclared.iterrows():
    LOG('    %-4s %-4s ~ %s  (rho %+.4f, reorders %.4f)'
        % (r['pos'], r['id'], r['nearest_input'], r['rho_nearest'], r['discordant']))
if undeclared.empty:
    LOG('    (none)')

LOG('')
LOG('  the closest approved input for each PROPOSED candidate, worst cell:')
P = R[R.proposed].sort_values('discordant').groupby('id').head(1).sort_values('discordant')
LOG(P[['id', 'pos', 'nearest_input', 'rho_nearest', 'discordant',
       'declared_component']].to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('m15 complete')
LOG.save()
