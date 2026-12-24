# -*- coding: utf-8 -*-
"""
m36 -- is the defensive-development association player development, or team context?

Round six asked, of the defender constructions specifically, whether the NEGATIVE relationships
"are professionally interpretable and supported by the data, or whether these constructions
primarily represent team context rather than player development".  That question cannot be
answered from the existing evidence, because every partial in it controls for age and the current
valuation and for nothing else.  This is the one measurement round six needs and does not have.

It is cheap: no permutation, no floor, no new construction.  Three things are measured.

1.  THE CONTEXT CONTROL.  Each construction's partial Spearman with the target is recomputed
    controlling for age and log market value (as before) and then for age, log market value AND
    the approved competitive and exposure columns -- `HC3` net league-level progression across the
    window, `HC2` the direction of the most recent league step, and `HE2` the minutes trajectory.
    Those three are the representation's own measures of "the player moved to a better team and
    plays more there".  If a defensive construction's association is team context wearing a
    performance label, controlling for them should collapse it towards zero.  If it is player
    development, it should survive.

2.  THE CONTEXT CORRELATION.  The rank correlation of each construction with `HC3` and `HE2`
    directly, which says whether the construction moves with a league-level step at all.

3.  THE DEFENSIVE-VOLUME / PASS-VOLUME PAIR.  If both families are reading team strength from
    opposite ends -- a defender at a better team defends less per 90 and passes more -- then the
    defensive-volume and pass-volume constructions should be NEGATIVELY correlated with each
    other.  That is a prediction the context reading makes and the development reading does not,
    so it is worth measuring rather than asserting.

Development data only.  Nothing is fitted, selected, implemented or written to any dataset.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
import _hcand as C
import _hist as H

LOG = M.Log('_m36.log')
LOG.head('TEAM CONTEXT OR PLAYER DEVELOPMENT -- THE CONTROL THAT DECIDES IT')

MIN_N = 200

#  the constructions round six put the question to, plus the comparators that make the answer
#  readable: the attacking construction that survived, and the pass-volume construction whose
#  association is real and whose interpretation is the mirror image of the defensive one
PROBE = {
    'DEF': [('Interceptions per 90', 'vs_prev'),
            ('Interceptions per 90', 'vs_mean_prior'),
            ('Interceptions per 90', 'slope'),
            ('Successful defensive actions per 90', 'vs_prev'),
            ('Successful defensive actions per 90', 'vs_mean_prior'),
            ('Successful defensive actions per 90', 'slope'),
            ('PAdj Interceptions', 'vs_mean_prior'),
            ('Assists per 90', 'vs_mean_prior'),
            ('Assists per 90', 'slope'),
            ('xG per 90', 'vs_mean_prior'),
            ('Passes per 90', 'slope'),
            ('Progressive passes per 90', 'slope'),
            ('Accurate passes, %', 'vs_mean_prior')],
    'MID': [('xA per 90', 'vs_mean_prior'),
            ('Key passes per 90', 'vs_mean_prior'),
            ('Goals per 90', 'vs_mean_prior'),
            ('Smart passes per 90', 'slope'),
            ('Average long pass length, m', 'slope'),
            ('Progressive passes per 90', 'slope'),
            ('Accurate passes, %', 'vs_mean_prior')],
    'FWD': [('Shots per 90', 'vs_mean_prior'),
            ('Touches in box per 90', 'vs_mean_prior'),
            ('Goals per 90', 'vs_mean_prior'),
            ('Smart passes per 90', 'slope'),
            ('Successful attacking actions per 90', 'slope'),
            ('Progressive runs per 90', 'slope')],
}

rows, pair_rows, tie_rows = [], [], []

def num(f, c):
    """m27's reader, verbatim: numeric, with the column's own validity mask applied."""
    if c not in f.columns:
        return np.full(len(f), np.nan)
    v = pd.to_numeric(f[c], errors='coerce').to_numpy(float)
    return np.where(M.valid(f, c).to_numpy(), v, np.nan)


for pos in M.OUTFIELD:
    d = M.load(pos, 'multi')
    prof = C.professional(d, pos, measured_only=True)
    comp = C.competitive(d, pos)
    expo = C.exposure(d, pos)

    #  the two covariates every partial in this study uses, built exactly as m27 builds them:
    #  age, and the log of the CUTOFF-season closing valuation (m27's `A1`)
    cf = H.cutoff_frame(d, pos)
    age = num(cf, 'age')
    _mv_end = num(cf, 'mv_season_end_eur')
    mvlog = np.log(np.where(_mv_end > 0, _mv_end, np.nan))
    #  and the representation's own three measures of "he moved to a better team and plays more"
    hc3 = np.asarray(comp['HC3_net_progression'][0], float)
    hc2 = np.asarray(comp['HC2_step_vs_prev'][0], float)
    he2 = np.asarray(expo['HE2_minutes_slope'][0], float)

    built = {}
    for metric, operator in PROBE[pos]:
        key = 'HB[%s]%s' % (metric, operator)
        if key not in prof:
            LOG('  MISSING %s / %s' % (pos, key))
            continue
        v = np.asarray(prof[key][0], float)
        built[(metric, operator)] = v
        tie_rows.append(dict(pos=pos, metric=metric, operator=operator,
                             tie_mass=X.tie_mass(v[np.isfinite(v)]),
                             share_at_own_peak=np.nan))
        for h in M.HORIZONS:
            #  the target, exactly as m27 reads it
            tgt = M.target_mask(d, h).to_numpy()
            yv = d['y_%d' % h].to_numpy(float)
            ok = np.isfinite(v) & np.isfinite(yv) & tgt
            if ok.sum() < MIN_N:
                continue
            base = X.partial_rho(v[ok], yv[ok], [age[ok], mvlog[ok]])
            ctrl = X.partial_rho(v[ok], yv[ok],
                                 [age[ok], mvlog[ok], hc3[ok], hc2[ok], he2[ok]])
            rows.append(dict(
                pos=pos, metric=metric, operator=operator, horizon=h, n=int(ok.sum()),
                partial_age_value=base, partial_plus_context=ctrl,
                shrinkage=(1.0 - abs(ctrl) / abs(base)) if np.isfinite(base) and abs(base) > 0
                else np.nan,
                sign_flips=bool(np.isfinite(base) and np.isfinite(ctrl)
                                and np.sign(base) != np.sign(ctrl)),
                rho_with_HC3=M.spearman(v[ok], hc3[ok]),
                rho_with_HC2=M.spearman(v[ok], hc2[ok]),
                rho_with_HE2=M.spearman(v[ok], he2[ok])))

    #  the prediction the context reading makes and the development reading does not
    for a, b in ((('Successful defensive actions per 90', 'vs_mean_prior'),
                  ('Passes per 90', 'slope')),
                 (('Interceptions per 90', 'vs_mean_prior'), ('Passes per 90', 'slope')),
                 (('Successful defensive actions per 90', 'vs_mean_prior'),
                  ('Accurate passes, %', 'vs_mean_prior')),
                 (('Interceptions per 90', 'vs_mean_prior'),
                  ('Assists per 90', 'vs_mean_prior'))):
        if a in built and b in built:
            u, w = built[a], built[b]
            ok = np.isfinite(u) & np.isfinite(w)
            if ok.sum() >= MIN_N:
                pair_rows.append(dict(
                    pos=pos, left='%s %s' % a, right='%s %s' % b, n=int(ok.sum()),
                    rho=M.spearman(u[ok], w[ok])))
    M.unload(pos, 'multi')

R = pd.DataFrame(rows)
M.out('m36_context_control.csv', R)
P = pd.DataFrame(pair_rows)
M.out('m36_context_pairs.csv', P)

LOG.sec('1  THE CONTEXT CONTROL, PER CONSTRUCTION AND HORIZON')
LOG(R.to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('')
LOG.sec('2  THE DEFENSIVE-VOLUME / PASS-VOLUME PREDICTION')
LOG(P.to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('m36 complete')
LOG.save()
