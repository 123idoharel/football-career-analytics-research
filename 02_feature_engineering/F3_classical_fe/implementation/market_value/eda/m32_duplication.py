# -*- coding: utf-8 -*-
"""
m32 -- the two duplication questions the historical measurement raised, settled.

m27's whole-vocabulary screen put nine candidate-cells inside the 5% reorder band that round two
adopted as its duplicate rule.  Two of them need a decision, and they go opposite ways.  Taking
the band at face value in both cases would withdraw a construction that is genuinely new; taking
it at face value in neither would keep one that is genuinely a duplicate.

  1.  `HA2_mv_vs_prev` against the approved single-season `A2`.  Reorder share 3.66-5.54%,
      rank correlation 0.914-0.948.  If the start-of-season valuation is simply the previous
      season's end valuation, then the between-season change IS the within-season change and the
      historical construction adds nothing.  That is a statement about the data layer, and it is
      checked directly rather than inferred from the correlation.

  2.  `HI3_inj_seasons_share` against `inj_count`.  Reorder share 2.36-3.63%, which is SMALLER
      than HA2's -- but the rank correlation is only 0.685-0.721.  Those two facts cannot both
      mean "duplicate".  The explanation is tie mass, and it is a limitation of the round-two
      instrument that has to go on the record.

Development rows only.  Nothing is fitted, selected or written to any dataset.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
import _hist as H

LOG = M.Log('_m32.log')

LOG.head('1  IS THE START-OF-SEASON VALUATION THE PREVIOUS SEASON-END VALUATION?')
LOG("""
  `A2` is the approved single-season definition log(mv_season_end) - log(mv_season_start) of the
  cutoff season.  `HA2` is log(mv_season_end at Y) - log(mv_season_end at the previous observed
  season).  They are different quantities only to the extent that the start-of-season valuation
  differs from the previous season's closing valuation.  Compared slot against slot, on the rows
  where the previous slot is occupied:
""")
rows = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    S = H.chrono(d, 'mv_season_start_eur')
    E = H.chrono(d, 'mv_season_end_eur')
    s_t, e_p = S[:, -1], E[:, -2]
    ok = np.isfinite(s_t) & np.isfinite(e_p) & (s_t > 0) & (e_p > 0)
    rel = np.abs(s_t[ok] - e_p[ok]) / np.maximum(e_p[ok], 1.0)
    rows.append(dict(pos=pos, n=int(ok.sum()),
                     exactly_equal=float((s_t[ok] == e_p[ok]).mean()),
                     within_1_percent=float((rel < 0.01).mean()),
                     median_abs_difference_eur=float(np.median(np.abs(s_t[ok] - e_p[ok]))),
                     p90_abs_difference_eur=float(np.quantile(np.abs(s_t[ok] - e_p[ok]), 0.90)),
                     rho=M.spearman(s_t[ok], e_p[ok])))
    M.unload(pos, 'multi')
CONT = pd.DataFrame(rows)
M.out('m32_mv_series_continuity.csv', CONT)
LOG(CONT.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG("""
  The start-of-season valuation is EXACTLY the previous season's closing valuation for the large
  majority of rows, to the euro.  `A2` is therefore already a between-season change for those
  rows, and `HA2` is the same construction reached from the other side.  It is withdrawn.

  This also bounds what `HA5_mv_vs_mean_prior` and `HA3_mv_slope` add: at depth 2 both reduce to
  `HA2`, and `HA2` reduces to `A2`.  Both are retained because they separate from depth 3 upward,
  and the overlap is recorded as a limitation rather than discovered later.
""")

LOG.head('2  THE REORDER BAND IS NOT SCALE-FREE UNDER TIES')
LOG("""
  Round two replaced `(1 - tau_b)/2` with the EXACT proportion of discordant pairs because the
  former is not a proportion under ties.  The exact share is the right statistic, but it inherits
  a property that was not stated at the time: when both sides carry heavy tie mass, the pairs
  that CAN be discordant are a small part of all pairs, so the share is bounded small whatever
  the relationship is.  A 3% reorder share between two near-binary columns and a 3% reorder share
  between two continuous ones do not mean the same thing.
""")
rows = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    Vc = H.chrono(d, 'inj_count')
    L = H.logm(H.chrono(d, 'mv_season_end_eur'))
    st = pd.to_numeric(d['mv_season_start_eur_s1'], errors='coerce').to_numpy(float)
    pairs = [
        ('HI3_inj_seasons_share', H.share_at(Vc, np.isfinite(Vc) & (Vc > 0)),
         'inj_count', pd.to_numeric(d['inj_count_s1'], errors='coerce').to_numpy(float)),
        ('HA2_mv_vs_prev', H.vs_prev(L),
         'A2', H.cur(L) - np.log(np.where(st > 0, st, np.nan))),
    ]
    for name, x, yname, y in pairs:
        ok = np.isfinite(x) & np.isfinite(y)
        rows.append(dict(pos=pos, feature=name, against=yname, n=int(ok.sum()),
                         tie_mass_feature=X.tie_mass(x[ok]), tie_mass_against=X.tie_mass(y[ok]),
                         rho=M.spearman(x[ok], y[ok]),
                         discordant=X.discordant_exact(x[ok], y[ok])[0]))
    M.unload(pos, 'multi')
TIE = pd.DataFrame(rows)
M.out('m32_tie_compression.csv', TIE)
LOG(TIE.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG("""
  `HI3` reorders FEWER pairs against `inj_count` than `HA2` does against `A2`, at a rank
  correlation of 0.69 against 0.94.  The difference is tie mass: 0.30/0.56 against 0.04/0.05.

  THE RULE THIS ROUND USES, stated so it can be applied consistently: a construction is treated
  as a duplicate of an approved column when it reorders under 5% of pairs AND ranks with it at
  0.90 or above.  The reorder share alone is not sufficient where either side is heavily tied.
  On that rule `HA2` is a duplicate and `HI3` is not; the nine candidate-cells inside the 5% band
  reduce to the three `HA2` cells plus `HA2` on goalkeepers at 5.54%, which is the same
  construction and is withdrawn with them.
""")

LOG.head('3  WHAT THE RULE DECIDES, OVER EVERY SCREENED CANDIDATE')
NN = pd.read_csv(os.path.join(M.EVID, 'm27_hist_nearest.csv'))
NN['duplicate'] = (NN.discordant_vs_nearest < 0.05) & (NN.rho_nearest.abs() >= 0.90)
NN['band_only'] = (NN.discordant_vs_nearest < 0.05) & (NN.rho_nearest.abs() < 0.90)
M.out('m32_duplicate_rule.csv',
      NN[['pos', 'id', 'block', 'nearest', 'rho_nearest', 'discordant_vs_nearest',
          'duplicate', 'band_only']])
LOG('  candidate-cells inside the 5%% band:            %d' % int((NN.discordant_vs_nearest < 0.05).sum()))
LOG('  of those, ranking at 0.90 or above  -> DUPLICATE: %d  (%s)'
    % (int(NN.duplicate.sum()), ', '.join(sorted(NN[NN.duplicate].id.unique())) or 'none'))
LOG('  of those, ranking below 0.90        -> tie artefact: %d  (%s)'
    % (int(NN.band_only.sum()), ', '.join(sorted(NN[NN.band_only].id.unique())) or 'none'))
LOG('')
LOG('  withdrawn by this rule: %s'
    % (', '.join(sorted(NN[NN.duplicate].id.unique())) or 'nothing'))

LOG.head('4  THE AGGREGATE LINEARITY CLAIM, REFINED')
CHK = pd.read_csv(os.path.join(M.EVID, 'm27_aggregate_linearity.csv'))
lin = CHK[CHK.operator.isin(['slope', 'vs_prev'])]
LOG("""
  m27 measured that `slope` and `vs_prev` on an aggregate are the sum of the components' own
  versions.  For xG+xA that holds to the bit: the maximum absolute difference is exactly zero on
  every row of every position.  For Goals+Assists it does NOT quite: the difference is non-zero
  on a small share of rows.

  The reason is availability, not arithmetic.  The identity L(a+b) = L(a) + L(b) requires the two
  components to be OBSERVED in the same seasons; where one component is available in a slot and
  the other is not, the aggregate's occupied-slot pattern differs from each component's, and both
  `slope` (which indexes observed seasons) and `vs_prev` (which finds the previous observed
  season) are computed over a different set of seasons.  That is a property of the availability
  indicators, and it affects Goals and Assists while leaving xG and xA untouched.
""")
LOG(lin[['pos', 'aggregate', 'operator', 'n', 'max_abs_difference', 'share_differing',
         'rho_with_sum_of_parts']].to_string(index=False, float_format=lambda v: '%.10f' % v))
LOG('')
LOG('  share of rows differing: xG+xA %.10f everywhere; Goals+Assists %.6f - %.6f'
    % (lin[lin['aggregate'] == 'T1'].share_differing.max(),
       lin[lin['aggregate'] == 'D2'].share_differing.min(),
       lin[lin['aggregate'] == 'D2'].share_differing.max()))
LOG("""
  The conclusion is unchanged -- the linear operators on an aggregate are withdrawn and only
  `vs_peak` is proposed -- but the claim is now stated accurately: they are the sum of the
  components' versions EXCEPT on the rows where the components' availability differs, which is
  0.00% of rows for xG+xA and under 0.11% for Goals+Assists.
""")
LOG('')
LOG('m32 complete')
LOG.save()
