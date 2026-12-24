# -*- coding: utf-8 -*-
"""
The historical candidate pool for market-value prediction.

Every construction here is a SINGLE COLUMN present on every row at every depth.  The panel holds
windows of depth 2, 3, 4 and 5; it is the values that thin out, never the column set.  That is
the same binding rule the classification specification adopted, and it is the reason no
construction below requires three or five observed seasons.

What is NOT here, deliberately:

  *  The single-season representation.  The approved seventeen engineered definitions and every
     approved raw input are the CUTOFF-SEASON component of the historical vector and are carried
     unchanged.  Nothing here redefines them; `HA2` is not `A2`, and the entry for each says why.

  *  Any construction that carries `_s2.._s5` as raw columns.  Four more copies of 88 metrics
     would be a 352-column expansion with no professional statement attached to any of it.  The
     window enters through operators that say something: a change, a level against a personal
     norm, a distance from a personal best, a direction.

  *  Any depth-conditional definition.

Nothing here is implemented.  No column is written to any dataset; these are definitions measured
against the development targets so the review can decide which of them become columns.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _hist as H

#  =============================================================================================
#  The professional metric sets.  CHOSEN FROM MEASURED EVIDENCE (m26 section 4) AND PROFESSIONAL
#  READING, not by taking every metric.  The review's instruction is to avoid excessive expansion
#  of the professional block, and the evidence says why each group gets the operators it gets:
#
#    GROUP A -- direct, directional measures of the player's own output.  All four operators: a
#               peak, a personal norm and a trend are all meaningful statements about them.
#    GROUP B -- bounded quality rates.  Three operators; `vs_prev` is excluded because a
#               one-season swing in a bounded rate is noise-dominated and because m26 shows these
#               track their own cutoff level far more closely than counts do.
#    GROUP C -- volume and style measures with no professionally defined direction.  `slope`
#               only: "his best interception season" is not an achievement, and his average
#               interception count describes his role rather than his quality.  Only the
#               trajectory -- which records a change of role or of team -- is interpretable, and
#               it must be read alongside the competitive-level block.
#    GROUP D -- the approved engineered aggregates, peak-relative only.  `max()` is not linear,
#               and the aggregate's own best season is usually not the season of both components'
#               bests, so `vs_peak` on a sum is a genuinely new column.
#
#               THE EXCLUSION OF THE LINEAR OPERATORS, STATED CORRECTLY (round five).  For any
#               linear operator L and a sum, L(a+b) == L(a) + L(b).  That identity is about the
#               OPERATORS; it is NOT by itself a statement that the aggregate's linear operators
#               are redundant with the proposal, and round four drew the stronger conclusion
#               without checking the two conditions it needs:
#
#                 (i)  BOTH components must carry that operator IN THE PROPOSED SET.  `slope(a+b)`
#                      can be reconstructed from `slope(a)` and `slope(b)` only if a reader has
#                      both.  `vs_prev` is carried by Group A alone; `slope` and `vs_mean_prior`
#                      by Groups A, B and C (`slope`) or A and B (`vs_mean_prior`).  Where a
#                      component sits outside the group that carries the operator, nothing in the
#                      representation rebuilds the aggregate's version of it.
#
#                 (ii) the aggregate and its components must be observed in the SAME seasons.  The
#                      aggregate is defined where both components are; each component's operator
#                      is defined where that component alone is.  Where availability differs, the
#                      two sides are computed over different season sets.
#
#               Audited cell by cell in `m33_refinement.py` section 3 and reported in
#               `HISTORICAL_INVENTORY.md` section 5.5.  Condition (i) fails in most cells, so for
#               those the exclusion is a CONSTRUCTION-STAGE CHOICE against expansion -- which is a
#               defensible position and a different claim from redundancy.  The `_CHECK` columns
#               stay in the pool so the measurement behind either claim remains reproducible.
#  =============================================================================================
#  Each set is capped at four, three and three (four for the goalkeeper style group), and every
#  member is in the top of its own cell on the m26 partial-association table.  The figure in the
#  comment is `abs_partial_max` from `m26_metric_profile.csv` -- the largest absolute partial
#  association of the metric's CUTOFF LEVEL with any horizon, on the multi-season population.
GROUP_A = {
    #  direct directional output
    #  ROUND SIX -- `Conceded goals per 90` REMOVED by review decision.  Its four historical
    #  constructions leave the block, which falls from 16 features to 12.  The metric moves to
    #  MEASURED_ONLY, so its evidence stays in the pool and the removal stays checkable.  The
    #  measurement supports the decision: as a historical construction family it is the weakest
    #  of the three, it is the only INVERTED metric in any Group A set (fewer conceded is
    #  better, so the sign of every operator has to be read backwards), and conceding is the
    #  outcome `Prevented goals per 90` already measures against expectation -- which is the
    #  goalkeeping quantity, net of the defence in front of him.
    'GK': ['Prevented goals per 90',        # .1027
           'Save rate, %'],                 # .0963
    #  ROUND FIVE -- REBALANCED, AND THE MEASUREMENT REVERSED THE PREMISE.  The round-four set
    #  was `PAdj Interceptions`, `xG per 90`, `Goals per 90`, `Assists per 90`: one defensive
    #  metric and three attacking ones, ordered by the cutoff-level partial.  The review asked
    #  whether a more balanced defensive/attacking representation is justified, and m33 section 2
    #  measured the two defensive candidates with the full instrument.  What it found is that the
    #  CUTOFF-LEVEL ORDERING IS ALMOST EXACTLY INVERTED BY THE DEVELOPMENT MEASUREMENT.  Cells
    #  clearing the per-feature block floor, pooled over the four operators (12 cells each):
    #
    #      metric                                marginal   partial   max |partial|
    #      Assists per 90                          12/12      8/12       .0230
    #      Interceptions per 90                     5/12      7/12       .0296
    #      Successful defensive actions per 90      6/12      5/12       .0265
    #      xG per 90                               12/12      3/12       .0182
    #      Goals per 90                            11/12      3/12       .0181
    #      PAdj Interceptions                       4/12      1/12       .0140
    #
    #  `Assists per 90`, last in the cell on the cutoff level (.0203) and the metric the premise
    #  pointed at for removal, is the STRONGEST of the six on historical constructions.
    #  `PAdj Interceptions`, third in the whole DEF vocabulary on the cutoff level (.0715), clears
    #  the partial in ONE cell of twelve.  So the set is rebalanced to two defensive and two
    #  attacking metrics, and the two it keeps are the two the measurement supports, not the two
    #  the level table ranked highest.  `PAdj Interceptions` and `Goals per 90` move to
    #  `MEASURED_ONLY` so both exclusions stay checkable.  The possession-adjustment trade-off is
    #  stated as a limitation in `HISTORICAL_INVENTORY.md` section 5.3, with the alternative set
    #  named so the review can take it without anything being re-run.
    'DEF': ['Interceptions per 90',                 # defensive  -- 5/12 marginal, 7/12 partial
            'Successful defensive actions per 90',  # defensive  -- 6/12 marginal, 5/12 partial
            'xG per 90',                            # attacking  -- 12/12 marginal, 3/12 partial
            'Assists per 90'],                      # attacking  -- 12/12 marginal, 8/12 partial
    'MID': ['xA per 90',                    # .0411
            'xG per 90',                    # .0374
            'Key passes per 90',            # .0352
            'Goals per 90'],                # .0347
    'FWD': ['Shots per 90',                 # .0942
            'Touches in box per 90',        # .0708
            'xG per 90',                    # .0553
            'Goals per 90'],                # .0477
}
GROUP_B = {
    #  bounded quality rates -- no `vs_prev`
    #
    #  GOALKEEPERS HAVE NO GROUP B.  The only bounded rate in the goalkeeper vocabulary that
    #  carries anything is `Save rate, %` (.0963), and that is a direct output measure sitting in
    #  Group A.  Every other GK rate is near zero on the measured partial: Aerial duels won, %
    #  .0203 · Accurate short / medium passes, % .0182 · Accurate passes, % .0180 · Accurate
    #  vertical passes, % .0106 · Accurate long passes, % .0056.  Carrying one of them to fill the
    #  slot would be filling a slot, not representing a player.
    'GK': [],
    'DEF': ['Duels won, %',                         # .0721
            'Aerial duels won, %',                  # .0673
            'Accurate passes, %'],                  # .0418
    #  ROUND FIVE.  `Accurate passes, %` is now CARRIED for midfielders, and the reason is worth
    #  stating precisely because it reverses a round-four decision.  Round four excluded it by a
    #  RULE -- Group B takes the strongest bounded rates of its own cell, and at .0281 on the
    #  cutoff-level partial it is outside the top 40% of that cell.  The review asked for the
    #  exclusion to be reconsidered against the MEASURED HISTORICAL ASSOCIATION rather than
    #  against the cutoff-level rank, and the measurement does not support it: the three
    #  constructions built from it clear their own per-feature block floor in 9 of 9 marginal
    #  cells and 3 of 9 partial cells, which is not a metric that carries nothing.  A
    #  cutoff-level rank is a statement about the LEVEL; this block is built from DEVELOPMENT,
    #  and the two are not the same quantity.  See `HISTORICAL_INVENTORY.md` section 5.4.
    #
    #  There is no three-metric limit.  Midfielders carry four bounded rates; the other cells
    #  carry what their own evidence supports.
    'MID': ['Accurate progressive passes, %',       # .0601
            'Aerial duels won, %',                  # .0544
            'Duels won, %',                         # .0542
            'Accurate passes, %'],                  # .0281 -- carried on the historical evidence
    'FWD': ['Aerial duels won, %',                  # .0671
            'Duels won, %',                         # .0588
            'Offensive duels won, %'],              # .0431
}
GROUP_C = {
    #  volume and style, no professionally defined direction -- `slope` only
    'GK': ['Average long pass length, m',           # .0904
           'Forward passes per 90',                 # .0862
           'Passes per 90',                         # .0804
           'Exits per 90'],                         # .0675
    'DEF': ['Average long pass length, m',          # .0735
            'Passes per 90',                        # .0675
            'Progressive passes per 90'],           # .0564
    'MID': ['Average long pass length, m',          # .0835
            'Progressive passes per 90',            # .0772
            'Smart passes per 90'],                 # .0666
    'FWD': ['Successful attacking actions per 90',  # .0815
            'Smart passes per 90',                  # .0672
            'Progressive runs per 90'],             # .0534
}
#  ---------------------------------------------------------------------------------------------
#  THE ROUND-FOUR PROPOSED SETS, FROZEN.  The round-five review asked for the candidate dimensions
#  BEFORE and AFTER the reduction.  A "before" figure that is retyped into a document is the
#  artefact that goes stale silently, so the before-state is kept here as data and counted by the
#  same arithmetic that counts the after-state.  These are NEVER used to build a construction --
#  only to count what was proposed.  `m35_verify5.py` asserts that.
#  ---------------------------------------------------------------------------------------------
PROPOSED_GROUP_A = {
    'GK': ['Prevented goals per 90', 'Save rate, %', 'Conceded goals per 90'],
    'DEF': ['PAdj Interceptions', 'xG per 90', 'Goals per 90', 'Assists per 90'],
    'MID': ['xA per 90', 'xG per 90', 'Key passes per 90', 'Goals per 90'],
    'FWD': ['Shots per 90', 'Touches in box per 90', 'xG per 90', 'Goals per 90'],
}
PROPOSED_GROUP_B = {
    'GK': [],
    'DEF': ['Duels won, %', 'Aerial duels won, %', 'Accurate passes, %'],
    'MID': ['Accurate progressive passes, %', 'Aerial duels won, %', 'Duels won, %'],
    'FWD': ['Aerial duels won, %', 'Duels won, %', 'Offensive duels won, %'],
}
#  and the round-four MEASURED_ONLY, frozen for the same reason
MEASURED_ONLY_R4 = {
    'GK': {'B': ['Accurate passes, %']},
    'MID': {'B': ['Accurate passes, %']},
}
PROPOSED_GROUP_C = {
    'GK': ['Average long pass length, m', 'Forward passes per 90', 'Passes per 90',
           'Exits per 90'],
    'DEF': ['Average long pass length, m', 'Passes per 90', 'Progressive passes per 90'],
    'MID': ['Average long pass length, m', 'Progressive passes per 90', 'Smart passes per 90'],
    'FWD': ['Successful attacking actions per 90', 'Smart passes per 90',
            'Progressive runs per 90'],
}

#  ---------------------------------------------------------------------------------------------
#  WITHDRAWN BY MEASUREMENT.  These stay defined, and stay measured by m27, because the evidence
#  for a withdrawal is part of the research record -- the same treatment `D10` got in round two.
#  m29 prints them under "measured and not proposed" and nowhere else.
#  ---------------------------------------------------------------------------------------------
WITHDRAWN = {
    #  the start-of-season valuation IS the previous season's closing valuation for 87.5-92.0% of
    #  rows, to the euro (m32 section 1), so the between-season change is the approved
    #  single-season `A2` reached from the other side: rho 0.914-0.948, reorders 3.66-5.54%.
    'HA2_mv_vs_prev': ('duplicates the approved single-season `A2`', 'HA2'),
    #  linear operators on a sum are the sum of the components' versions (m27, m32 section 4)
    'HG_D2_slope_CHECK': ("arithmetically the sum of its components' slopes", 'HG_D2'),
    'HG_D2_vs_prev_CHECK': ("arithmetically the sum of its components' changes", 'HG_D2'),
    'HG_T1_slope_CHECK': ("arithmetically the sum of its components' slopes", 'HG_T1'),
    'HG_T1_vs_prev_CHECK': ("arithmetically the sum of its components' changes", 'HG_T1'),
}

#  metrics where a LOWER value is the better one, so the "peak" is the minimum
LOWER_IS_BETTER = {'Conceded goals per 90', 'xG against per 90', 'Fouls per 90',
                   'Yellow cards per 90'}

OPERATORS_A = ['vs_prev', 'vs_mean_prior', 'vs_peak', 'slope']
OPERATORS_B = ['vs_mean_prior', 'vs_peak', 'slope']
OPERATORS_C = ['slope']

#  Group D: the approved engineered aggregates, built from slot matrices of their own components
AGGREGATES = {
    'HG_D2': ('D2', ['Goals per 90', 'Assists per 90'], M.OUTFIELD),
    'HG_T1': ('T1', ['xG per 90', 'xA per 90'], M.OUTFIELD),
}


def op(name, V, higher_is_better=True):
    if name == 'vs_prev':
        return H.vs_prev(V)
    if name == 'vs_mean_prior':
        return H.vs_mean_prior(V)
    if name == 'vs_peak':
        return H.vs_peak(V, higher_is_better)
    if name == 'slope':
        return H.slope(V)
    raise ValueError(name)


#  Metrics that are MEASURED but NOT PROPOSED, with the reason each one is out.  They stay in the
#  pool for the same reason `WITHDRAWN` does: the claim that they carry nothing is a measurement,
#  so it has to be measurable, and a reader has to be able to check it.  `MEASURED_ONLY` is read
#  by the pool builder and ignored by the proposal, so a metric here can never be proposed.
MEASURED_ONLY = {
    'GK': {'B': ['Accurate passes, %'], 'A': ['Conceded goals per 90']},    # .0180 -- bottom decile; GK has no Group B at all
    #  ROUND FIVE.  The two metrics the defender rebalance dropped.  Both are MEASURED -- `Goals
    #  per 90` by m27, `PAdj Interceptions` by m27 and again by m33 section 2 alongside its
    #  replacements -- so both exclusions are checkable rather than asserted.
    #    PAdj Interceptions  --  4/12 marginal, 1/12 partial.  Third in the entire DEF vocabulary
    #                           on the CUTOFF LEVEL (.0715) and almost nothing on development.
    #    Goals per 90        -- 11/12 marginal, 3/12 partial, max |partial| .0181, against
    #                           `xG per 90` at 12/12, 3/12 and .0182 -- the same, on a metric
    #                           whose season-to-season stability for defenders is .192, the
    #                           lowest in the DEF vocabulary.  The goals-against-expected gap is
    #                           already carried at the cutoff by the approved `D3`.
    'DEF': {'A': ['PAdj Interceptions', 'Goals per 90']},
    #  ROUND FIVE.  The midfielder entry was PROMOTED out of this dict into `GROUP_B['MID']`;
    #  the comment there records why.  The goalkeeper entry stays, and the asymmetry is the
    #  point: for goalkeepers the metric clears its floor in 0 of 9 marginal and 0 of 9 partial
    #  cells, which is a genuine zero, and for midfielders it cleared 9 of 9 and 3 of 9.
}


def professional(d, pos, measured_only=True):
    """Every Block-B construction for one cell: {id: (values, source metric, operator)}.

    With `measured_only=False` this returns the PROPOSED set only, which is what the
    dimensionality count and the proposal's metric tables use.
    """
    out = {}
    extra = MEASURED_ONLY.get(pos, {}) if measured_only else {}
    for group, ops, letter in ((GROUP_A, OPERATORS_A, 'A'), (GROUP_B, OPERATORS_B, 'B'),
                               (GROUP_C, OPERATORS_C, 'C')):
        for m in list(group.get(pos, [])) + list(extra.get(letter, [])):
            if not H.present(d, m):
                continue
            V = H.chrono(d, m)
            hib = m not in LOWER_IS_BETTER
            for o in ops:
                out['HB[%s]%s' % (m, o)] = (op(o, V, hib), m, o)
    for hid, (src, comps, scope) in AGGREGATES.items():
        if pos not in scope or not all(H.present(d, c) for c in comps):
            continue
        V = sum(H.chrono(d, c) for c in comps)
        out['%s_vs_peak' % hid] = (H.vs_peak(V, True), src, 'vs_peak')
        #  the linear operators are carried ONLY so the redundancy claim is measured, not assumed
        out['%s_slope_CHECK' % hid] = (H.slope(V), src, 'slope')
        out['%s_vs_prev_CHECK' % hid] = (H.vs_prev(V), src, 'vs_prev')
    return out


#  =============================================================================================
#  Block A -- economic development
#  =============================================================================================
def _mvlog(d):
    return H.logm(H.chrono(d, 'mv_season_end_eur'))


def _col1(d, name):
    return pd.to_numeric(d[name], errors='coerce').to_numpy(float) if name in d.columns \
        else np.full(len(d), np.nan)


def _year(d, c):
    if c not in d.columns:
        return np.full(len(d), np.nan)
    return pd.to_datetime(d[c], errors='coerce').dt.year.to_numpy(float)


def _oldest(d, base):
    """The value in the oldest occupied slot of a family."""
    V = H.chrono(d, base)
    ok = np.isfinite(V)
    out = np.full(len(d), np.nan)
    has = ok.any(axis=1)
    idx = np.argmax(ok, axis=1)
    out[has] = V[np.arange(len(d))[has], idx[has]]
    return out


def economic(d, pos):
    L = _mvlog(d)
    cur = H.cur(L)
    raw_fee = _col1(d, 'tm_prior_max_fee_eur_s1')
    fee1 = np.log1p(np.where(np.isfinite(raw_fee) & (raw_fee >= 0), raw_fee, np.nan))
    season = _col1(d, 'season')
    cnt1 = _col1(d, 'tm_prior_paid_transfer_count_s1')
    mv1 = _col1(d, 'tm_prior_move_count_s1')
    fee_old_raw = _oldest(d, 'tm_prior_max_fee_eur')
    fee_old = np.log1p(np.where(np.isfinite(fee_old_raw) & (fee_old_raw >= 0),
                                fee_old_raw, np.nan))
    mv_old = _oldest(d, 'tm_prior_move_count')
    peak = H.peak(L, True)
    trough = H.trough(L, True)
    return {
        'HA1_mv_vs_peak': (cur - peak, 'economic'),
        'HA2_mv_vs_prev': (H.vs_prev(L), 'economic'),
        'HA3_mv_slope': (H.slope(L), 'economic'),
        'HA4_seasons_since_mv_peak': (H.seasons_since_peak(L, True), 'economic'),
        'HA5_mv_vs_mean_prior': (H.vs_mean_prior(L), 'economic'),
        'HA6_mv_drawdown': (peak - trough, 'economic'),
        'HA7_max_fee_log': (fee1, 'economic'),
        'HA8_years_since_max_fee': (season - _year(d, 'tm_prior_max_fee_date_s1'), 'economic'),
        'HA9_fee_vs_value': (fee1 - cur, 'economic'),
        'HA10_paid_transfers': (cnt1, 'economic'),
        'HA11_fee_record_growth': (fee1 - fee_old, 'economic'),
        'HA12_moves_in_window': (mv1 - mv_old, 'economic'),
    }


#  =============================================================================================
#  Block C -- competitive-level development.  Tiers are ORDINAL and lower numbers are stronger.
#  No construction subtracts one tier from another or assumes equal spacing; all of them are
#  membership, sign or share statements.
#  =============================================================================================
def _level_block(d, base, prefix):
    V = H.chrono(d, base)
    cur, prv = H.cur(V), H.prev(V)
    best = H.trough(V, True)                      # lower number is stronger, so best = minimum
    mins = H.chrono(d, 'minutes')
    at_best = np.isfinite(V) & np.isclose(V, best[:, None], rtol=0, atol=0)
    #  ordinal moves, counted chronologically: a DECREASE in tier number is a move upward
    diff = np.diff(V, axis=1)
    up = np.nansum(np.where(np.isfinite(diff) & (diff < 0), 1.0, 0.0), axis=1)
    down = np.nansum(np.where(np.isfinite(diff) & (diff > 0), 1.0, 0.0), axis=1)
    seen = np.isfinite(V).sum(axis=1)
    return {
        '%s1_at_best' % prefix: (np.where(np.isfinite(cur) & np.isfinite(best),
                                          (cur <= best).astype(float), np.nan), 'context'),
        '%s2_step_vs_prev' % prefix: (np.sign(prv - cur), 'context'),
        '%s3_net_progression' % prefix: (np.where(seen >= 2, up - down, np.nan), 'context'),
        '%s4_minutes_share_at_best' % prefix: (H.weighted_share(V, mins, at_best), 'context'),
        '%s5_seasons_share_at_best' % prefix: (H.share_at(V, at_best), 'context'),
    }


def competitive(d, pos):
    out = {}
    if H.present(d, 'tier'):
        out.update(_level_block(d, 'tier', 'HC'))
    if H.present(d, 'club_tier'):
        out.update(_level_block(d, 'club_tier', 'HK'))
    return out


#  =============================================================================================
#  Block E -- playing-time and role development
#  =============================================================================================
def exposure(d, pos):
    Vm = H.chrono(d, 'minutes')
    Va = H.chrono(d, 'matches')
    anym = np.isfinite(Vm).any(axis=1)
    tot = np.where(anym, np.nansum(np.where(np.isfinite(Vm), Vm, 0.0), axis=1), np.nan)
    worst = H.trough(Vm, True)
    mpa = np.where(np.isfinite(Vm) & np.isfinite(Va) & (Va > 0), Vm / np.maximum(Va, 1e-9),
                   np.nan)
    out = {
        'HE1_minutes_vs_prev': (H.vs_prev(Vm), 'exposure'),
        'HE2_minutes_slope': (H.slope(Vm), 'exposure'),
        'HE3_minutes_total': (tot, 'exposure'),
        'HE4_minutes_worst_season': (worst, 'exposure'),
        'HE5_minutes_vs_peak': (H.vs_peak(Vm, True), 'exposure'),
        'HE6_minutes_share_current': (np.where(tot > 0, H.cur(Vm) / np.maximum(tot, 1e-9),
                                               np.nan), 'exposure'),
        'HE7_mpa_vs_prev': (H.vs_prev(mpa), 'exposure'),
        'HE8_mpa_slope': (H.slope(mpa), 'exposure'),
        'HE9_matches_vs_prev': (H.vs_prev(Va), 'exposure'),
    }
    #  availability history: injury is an exposure story, carried as a measured sub-block rather
    #  than assumed to belong
    if H.present(d, 'inj_days_out') and H.present(d, 'inj_count'):
        Vi = H.chrono(d, 'inj_days_out')
        Vc = H.chrono(d, 'inj_count')
        anyi = np.isfinite(Vi).any(axis=1)
        itot = np.where(anyi, np.nansum(np.where(np.isfinite(Vi), Vi, 0.0), axis=1), np.nan)
        out['HI1_inj_days_total'] = (itot, 'injury')
        out['HI2_inj_days_vs_prev'] = (H.vs_prev(Vi), 'injury')
        out['HI3_inj_seasons_share'] = (H.share_at(Vc, np.isfinite(Vc) & (Vc > 0)), 'injury')
        out['HI4_inj_days_slope'] = (H.slope(Vi), 'injury')
    return out


#  =============================================================================================
#  Block W -- window bookkeeping.  Weak by expectation and carried for interpretability: they
#  preserve the distinction between observed-season progression and elapsed calendar time, which
#  differ exactly when the player has a gap season.
#  =============================================================================================
def window(d, pos):
    return {
        'HW1_observed_seasons': (H.depth(d), 'window'),
        'HW2_calendar_span': (_col1(d, 'span_years'), 'window'),
        'HW3_gap_seasons': (_col1(d, 'n_gap_years'), 'window'),
    }


#  =============================================================================================
#  Cross-block hypotheses.  MEASURED, not proposed in advance.  Classification proposed none and
#  recorded the hypotheses instead; the same standard applies here, and the proposal reports what
#  the measurement said either way.
#  =============================================================================================
LEAD_METRIC = {'GK': 'Prevented goals per 90', 'DEF': 'Progressive runs per 90',
               'MID': 'Progressive runs per 90', 'FWD': 'xG per 90'}


def cross(d, pos):
    L = _mvlog(d)
    price = H.slope(L)
    m = LEAD_METRIC.get(pos)
    if m is None or not H.present(d, m):
        return {}
    perf = H.slope(H.chrono(d, m))
    mins = H.slope(H.chrono(d, 'minutes'))
    return {
        'HX1_price_vs_performance': (np.sign(price) - np.sign(perf), 'cross'),
        'HX2_price_without_performance': (
            np.where(np.isfinite(price) & np.isfinite(perf),
                     ((price > 0) & (perf < 0)).astype(float), np.nan), 'cross'),
        'HX3_performance_vs_exposure': (np.sign(perf) - np.sign(mins), 'cross'),
    }


def all_blocks(d, pos):
    """Every candidate for one cell: {id: (values, block)}."""
    out = {}
    for fn in (economic, competitive, exposure, window, cross):
        out.update(fn(d, pos))
    for k, (v, src, o) in professional(d, pos).items():
        out[k] = (v, 'professional')
    return out


def professional_sources(d, pos):
    """{id: (source metric, operator)} for the Block-B constructions, for the level check."""
    return {k: (src, o) for k, (v, src, o) in professional(d, pos).items()}


#  =============================================================================================
#  ROUND SEVEN -- THE FINAL STRUCTURE
#
#  Round six decided per OPERATOR, which the review judged to be preliminary feature selection
#  carried out during feature engineering.  Round seven decides per SOURCE METRIC: a metric is
#  either in the historical representation with all three linear operators, or it is out.  The
#  peak-relative operator is excluded everywhere -- that was round six's one structural finding
#  and it is the only operator-level decision retained (m37 section 3.1: the largest absolute
#  partial of the four operators, the only one below its own floor, 11.4% tie mass at zero).
#
#  The structure is SHARED first and tailored only where a position genuinely needs it.
#  =============================================================================================
FINAL_OPERATORS = ['vs_prev', 'vs_mean_prior', 'slope']

#  The nine dimensions every outfield player is valued on, with identical definitions in all
#  three positions.  Four of OUTPUT (expected and actual, scoring and creating), two of
#  PROGRESSION (by pass and by carry), one of RELIABILITY, two of CONTEST.
FINAL_SHARED = [
    'xG per 90',                   # chance quality received
    'xA per 90',                   # chance quality created
    'Goals per 90',                # the scoring outcome
    'Assists per 90',              # the creating outcome
    'Progressive passes per 90',   # progression by pass
    #  ADDED BY THE ROUND-SEVEN POOL REVIEW.  It had been proposed for forwards only, so for
    #  defenders and midfielders it was never measured rather than measured and rejected.
    #  Measured now (m39b) it is the STRONGEST omitted metric in all three outfield positions
    #  -- DEF .0460, MID .0403, FWD .0358 median |partial|, one sign in every cell -- and it
    #  beats every metric the shared core already carried in DEF and MID.  Progression by
    #  carry is a distinct professional act from progression by pass, and the core had only
    #  the pass.
    'Progressive runs per 90',     # progression by carry
    'Accurate passes, %',          # passing reliability, bounded rate
    'Duels won, %',                # contest success, bounded rate
    'Aerial duels won, %',         # aerial contest success, bounded rate
]

#  Goalkeeping is a different job and needs its own metrics.  `Accurate passes, %` is carried
#  with the SAME definition as outfield, so one column spans all four positions.
FINAL_GK = [
    'Prevented goals per 90',      # shot-stopping net of the chances faced
    'Save rate, %',                # the share of shots on target saved
    'Accurate passes, %',          # distribution reliability -- the shared definition
]

#  Position-specific additions, each one because the shared core cannot express something the
#  position is actually valued on.
FINAL_EXTRA = {
    #  the shared core contains no defensive metric at all, and defending is what a defender is
    #  for.  Both are measured and their direction is discussed in the proposal.
    'DEF': ['Interceptions per 90', 'Successful defensive actions per 90'],
    #  creation VOLUME as distinct from creation QUALITY, which `xA per 90` already carries
    'MID': ['Key passes per 90'],
    #  shot volume and box presence: the centre-forward's positional signature, and neither is
    #  expressible as chance quality
    'FWD': ['Shots per 90', 'Touches in box per 90'],
}


def final_metrics(pos):
    """The round-seven source metrics for one position, in document order."""
    if pos == 'GK':
        return list(FINAL_GK)
    return list(FINAL_SHARED) + list(FINAL_EXTRA.get(pos, []))


def final_professional(d, pos):
    """{id: (values, metric, operator)} for the round-seven set -- three operators per metric."""
    out = {}
    for m in final_metrics(pos):
        if not H.present(d, m):
            continue
        V = H.chrono(d, m)
        hib = m not in LOWER_IS_BETTER
        for o in FINAL_OPERATORS:
            out['HB[%s]%s' % (m, o)] = (op(o, V, hib), m, o)
    return out


def final_count(pos):
    return len(final_metrics(pos)) * len(FINAL_OPERATORS)
