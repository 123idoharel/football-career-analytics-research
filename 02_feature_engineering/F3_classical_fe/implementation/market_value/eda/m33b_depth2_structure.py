# -*- coding: utf-8 -*-
"""
m33b -- the exact structure of Block A at depth 2.

m33 section 1 produced one number that needs explaining rather than reporting.  At depth 2, `HA5`
and `HA1` reorder ZERO pairs -- they never disagree about which of two players is higher -- and yet
they rank-correlate at only 0.78-0.82.  A rank correlation that low with no discordant pair at all
can only come from TIES, and the tie masses say where they are: 0.2728 for `HA1` against 0.0058
for `HA5`.

The explanation is arithmetic, and this script checks it rather than asserting it.  At depth 2 the
window holds exactly two seasons, so

    peak      == max(mv_t, mv_{t-1})
    HA1       == mv_t - max(mv_t, mv_{t-1})  ==  min(0, mv_t - mv_{t-1})
    HA5       == mv_t - mean(prior)          ==  mv_t - mv_{t-1}

so `HA1` IS `HA5` censored at zero: identical wherever the player is below his own peak, and
flattened to a single value wherever he is at it.  That is why the two never disagree and why one
of them carries a quarter of its rows at one value.  It matters for the proposal because it is the
exact sense in which the two are and are not the same feature: `HA1` keeps only the downside,
`HA5` keeps both sides, and at depth 3 and above they stop being a transform of each other at all.

Nothing is fitted, selected or written to any dataset.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
import _hist as H
import _hcand as C

LOG = M.Log('_m33b.log')
LOG.head('BLOCK A AT DEPTH 2 -- THE EXACT STRUCTURE')

rows = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    econ = C.economic(d, pos)
    v = {k.split('_')[0]: np.asarray(econ[k][0], float) for k in econ}
    dep = H.depth(d)
    at2 = float((dep == 2).mean())
    for lab, sel in (('depth 2', dep == 2), ('depth 3+', dep >= 3)):
        a1, a5, a3, a2 = v['HA1'], v['HA5'], v['HA3'], v['HA2']
        ok = sel & np.isfinite(a1) & np.isfinite(a5)
        cens = np.minimum(0.0, a5)
        rows.append(dict(
            pos=pos, stratum=lab, n=int(ok.sum()), share_of_cell_at_depth_2=at2,
            #  HA1 == min(0, HA5)?
            share_HA1_equals_censored_HA5=float(
                np.isclose(a1[ok], cens[ok], rtol=0, atol=1e-9).mean()) if ok.sum() else np.nan,
            max_abs_difference=float(np.nanmax(np.abs(a1[ok] - cens[ok]))) if ok.sum() else np.nan,
            share_at_own_peak=float((a1[ok] >= -1e-9).mean()) if ok.sum() else np.nan,
            tie_mass_HA1=X.tie_mass(a1[ok]) if ok.sum() else np.nan,
            tie_mass_HA5=X.tie_mass(a5[ok]) if ok.sum() else np.nan,
            #  and the other two exact coincidences, stated as shares rather than as claims
            share_HA5_equals_HA2=float(np.isclose(
                a5[sel & np.isfinite(a5) & np.isfinite(a2)],
                a2[sel & np.isfinite(a5) & np.isfinite(a2)], rtol=0, atol=1e-9).mean()),
            rho_HA3_HA5=abs(M.spearman(a3[sel & np.isfinite(a3) & np.isfinite(a5)],
                                       a5[sel & np.isfinite(a3) & np.isfinite(a5)]))))
    M.unload(pos, 'multi')

S = pd.DataFrame(rows)
M.out('m33b_depth2_structure.csv', S)
LOG(S.to_string(index=False, float_format=lambda v: '%.6f' % v))
LOG('')
LOG('  HA1 == min(0, HA5) on %.6f of depth-2 rows (max difference %.3e);'
    % (S[S.stratum == 'depth 2'].share_HA1_equals_censored_HA5.min(),
       S[S.stratum == 'depth 2'].max_abs_difference.max()))
LOG('  and on %.6f of depth-3-and-above rows, where the identity no longer holds.'
    % S[S.stratum == 'depth 3+'].share_HA1_equals_censored_HA5.max())
LOG('')
LOG('m33b complete')
LOG.save()
