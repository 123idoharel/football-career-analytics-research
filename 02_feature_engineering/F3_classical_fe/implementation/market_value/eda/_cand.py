# -*- coding: utf-8 -*-
"""
Every proposed construction, defined ONCE.

The career-classification study learned this the hard way: when a candidate's arithmetic lives in
two scripts, the scoring script and the proposal can silently drift apart.  Every m-script that
touches a candidate imports it from here, so the validity audit, the evidence tables, the figures
and the proposal all score identical arithmetic.

Each entry carries:
    id          stable identifier used in the evidence files and the proposal
    name        a readable name
    fn          (frame, pos) -> Series aligned to the frame's index, NaN where undefined
    comp        the raw inputs it is built from, against which its gain is measured
    positions   where it is applicable -- COMPUTED from the cell vocabulary, never asserted
    family      grouping for the proposal
    needs_ref   True if the definition requires a population reference computed on development
                rows (these are flagged everywhere and carry their own limitation)

Nothing here is applied to a dataset.  These are definitions under evaluation.
"""
import numpy as np
import pandas as pd

import _mv as M

EPS = 1e-12


def _num(d, c):
    v = pd.to_numeric(d[c], errors='coerce') if c in d.columns else pd.Series(np.nan,
                                                                             index=d.index)
    return v.where(M.valid(d, c)) if c in d.columns else v


def _ratio(num, den, min_den=EPS):
    """x / y, UNDEFINED (NaN) where the denominator is zero -- never zero.

    The historical build asserted this rule as its own validation group: a ratio with no
    denominator is not a zero ratio, and conflating them fabricates a measurement.
    """
    den = den.where(den.abs() > min_den)
    return num / den


def _log(v):
    return np.log(v.where(v > 0))


#  ---------------------------------------------------------------------------------------------
#  A -- economic position and trajectory
#  ---------------------------------------------------------------------------------------------

def a1_log_value(d, pos):
    return _log(_num(d, 'mv_season_end_eur'))


def a2_within_season_log_change(d, pos):
    return _log(_num(d, 'mv_season_end_eur')) - _log(_num(d, 'mv_season_start_eur'))


def a3_within_season_ratio(d, pos):
    return _ratio(_num(d, 'mv_season_end_eur'), _num(d, 'mv_season_start_eur'))


def a4_value_per_age(d, pos):
    return _ratio(_log(_num(d, 'mv_season_end_eur')), _num(d, 'age'))


def a5_value_vs_tier_season(d, pos):
    """log value minus the development median log value of the same league tier and season.

    Population-dependent: the reference is a table of medians.  Computed on development rows and
    applied as a fixed map; it is NOT re-estimated per row.
    """
    lv = _log(_num(d, 'mv_season_end_eur'))
    key = d.tier.astype('Int64').astype(str) + '|' + d.season.astype(str)
    ref = lv.groupby(key).transform('median')
    return lv - ref


def a6_value_vs_age_expectation(d, pos):
    """log value minus the development median log value of players of the same age.

    The scouting quantity: is this player expensive or cheap FOR HIS AGE?  Population-dependent
    in the same sense as A5.
    """
    lv = _log(_num(d, 'mv_season_end_eur'))
    ref = lv.groupby(d.age.astype('Int64').astype(str)).transform('median')
    return lv - ref


def a7_age_vs_value_expectation(d, pos):
    """age minus the development median age of players at the same value decile.

    The mirror of A6, expressed in years rather than log euros, so that the two can be compared
    rather than assumed equivalent.
    """
    lv = _log(_num(d, 'mv_season_end_eur'))
    try:
        dec = pd.qcut(lv, 10, duplicates='drop').astype(str)
    except (ValueError, IndexError):
        return pd.Series(np.nan, index=d.index)
    age = _num(d, 'age')
    return age - age.groupby(dec).transform('median')


#  ---------------------------------------------------------------------------------------------
#  B -- playing exposure
#  ---------------------------------------------------------------------------------------------

def b1_minutes_per_match(d, pos):
    return _ratio(_num(d, 'minutes'), _num(d, 'matches'))


def b2_minutes_share_of_season(d, pos):
    """Minutes as a share of the maximum minutes observed in the same tier and season.

    Population-dependent.  A plain minutes count is not comparable across competitions with
    different fixture counts; this expresses the same quantity on a common scale.
    """
    mn = _num(d, 'minutes')
    key = d.tier.astype('Int64').astype(str) + '|' + d.season.astype(str)
    return _ratio(mn, mn.groupby(key).transform(lambda s: s.quantile(0.95)))


def b3_availability(d, pos):
    """One minus the share of a calendar year lost to recorded injury."""
    return 1.0 - _ratio(_num(d, 'inj_days_out'), pd.Series(365.0, index=d.index))


def b4_injury_burden_per_spell(d, pos):
    return _ratio(_num(d, 'inj_days_out'), _num(d, 'inj_count'))


#  ---------------------------------------------------------------------------------------------
#  C -- competitive context
#  ---------------------------------------------------------------------------------------------

def c1_club_standing_vs_league(d, pos):
    """Club tier read against league tier: a strong club in a weak division, or the reverse.

    Both are ordinals on different scales, so the difference is taken after putting each on its
    own 0-1 range -- an affine rescaling of two approved ordinals, not a new measurement.
    """
    t = _num(d, 'tier')
    c = _num(d, 'club_tier')
    return ((8.0 - t) / 7.0) - ((4.0 - c) / 3.0)


def c2_value_in_context(d, pos):
    """log value minus the development median log value of the same CLUB tier.

    Population-dependent.  Separates "well paid for this club" from "at a well-paying club".
    """
    lv = _log(_num(d, 'mv_season_end_eur'))
    return lv - lv.groupby(d.club_tier.astype('Int64').astype(str)).transform('median')


#  ---------------------------------------------------------------------------------------------
#  D -- professional production, position-appropriate
#  ---------------------------------------------------------------------------------------------

def d1_expected_involvement(d, pos):
    return _num(d, 'xG per 90') + _num(d, 'xA per 90')


def d2_goal_involvement(d, pos):
    return _num(d, 'Goals per 90') + _num(d, 'Assists per 90')


def d3_overperformance(d, pos):
    """Goals scored above the expected-goals rate: finishing beyond the chances created."""
    return _num(d, 'Goals per 90') - _num(d, 'xG per 90')


def d4_defensive_volume(d, pos):
    return _num(d, 'Successful defensive actions per 90') + _num(d, 'Interceptions per 90')


def d5_progression_share(d, pos):
    """Share of a player's passing that moves the ball forward."""
    return _ratio(_num(d, 'Progressive passes per 90'), _num(d, 'Passes per 90'))


def d6_successful_passes(d, pos):
    """Volume multiplied by accuracy -- the classical 'successful actions' form.

    The career-classification study found six of eleven such constructions close to being the
    volume they were built from; it is re-measured here rather than carried over.
    """
    return _num(d, 'Passes per 90') * _num(d, 'Accurate passes, %') / 100.0


def d7_duel_success(d, pos):
    return _num(d, 'Duels per 90') * _num(d, 'Duels won, %') / 100.0


def d8_gk_shot_stopping(d, pos):
    """Goals prevented against the expected-goals rate faced."""
    return _num(d, 'Prevented goals per 90')


def d9_gk_workload(d, pos):
    return _num(d, 'Shots against per 90')


def d10_gk_goals_vs_expected(d, pos):
    return _num(d, 'xG against per 90') - _num(d, 'Conceded goals per 90')


#  ---------------------------------------------------------------------------------------------
#  E -- cross-category combinations, each with a stated mechanism
#  ---------------------------------------------------------------------------------------------

def e1_value_per_minute(d, pos):
    """What the market pays per minute actually played."""
    return _ratio(_log(_num(d, 'mv_season_end_eur')), _num(d, 'minutes') / 1000.0)


def e2_production_per_value(d, pos):
    """Expected involvement relative to the valuation: production the market has not yet paid for."""
    return _ratio(d1_expected_involvement(d, pos), _log(_num(d, 'mv_season_end_eur')))


def e3_young_and_playing(d, pos):
    """Minutes weighted by how far the player is from the end of a typical career.

    A product, so the arithmetic defect the classification study measured in 32 of 32 cells --
    domination by whichever factor varies more in relative terms -- is tested for explicitly.
    """
    return _num(d, 'minutes') * (35.0 - _num(d, 'age')).clip(lower=0)


def e4_value_times_age(d, pos):
    return _log(_num(d, 'mv_season_end_eur')) * _num(d, 'age')


CANDIDATES = [
    dict(id='A1', name='log season-end valuation', fn=a1_log_value,
         comp=['mv_season_end_eur'], family='economic level', needs_ref=False),
    dict(id='A2', name='within-season log value change', fn=a2_within_season_log_change,
         comp=['mv_season_end_eur', 'mv_season_start_eur'], family='economic trajectory',
         needs_ref=False),
    dict(id='A3', name='within-season value ratio', fn=a3_within_season_ratio,
         comp=['mv_season_end_eur', 'mv_season_start_eur'], family='economic trajectory',
         needs_ref=False),
    dict(id='A4', name='log value per year of age', fn=a4_value_per_age,
         comp=['mv_season_end_eur', 'age'], family='economic level', needs_ref=False),
    dict(id='A5', name='value against tier-and-season median', fn=a5_value_vs_tier_season,
         comp=['mv_season_end_eur', 'tier'], family='economic level', needs_ref=True),
    dict(id='A6', name='value against age expectation', fn=a6_value_vs_age_expectation,
         comp=['mv_season_end_eur', 'age'], family='economic level', needs_ref=True),
    dict(id='A7', name='age against value expectation', fn=a7_age_vs_value_expectation,
         comp=['age', 'mv_season_end_eur'], family='economic level', needs_ref=True),
    dict(id='B1', name='minutes per match', fn=b1_minutes_per_match,
         comp=['minutes', 'matches'], family='exposure', needs_ref=False),
    dict(id='B2', name='minutes share of the tier-season maximum', fn=b2_minutes_share_of_season,
         comp=['minutes', 'tier'], family='exposure', needs_ref=True),
    dict(id='B3', name='availability', fn=b3_availability,
         comp=['inj_days_out'], family='exposure', needs_ref=False),
    dict(id='B4', name='injury days per spell', fn=b4_injury_burden_per_spell,
         comp=['inj_days_out', 'inj_count'], family='exposure', needs_ref=False),
    dict(id='C1', name='club standing against league level', fn=c1_club_standing_vs_league,
         comp=['tier', 'club_tier'], family='context', needs_ref=False),
    dict(id='C2', name='value against club-tier median', fn=c2_value_in_context,
         comp=['mv_season_end_eur', 'club_tier'], family='context', needs_ref=True),
    dict(id='D1', name='expected involvement', fn=d1_expected_involvement,
         comp=['xG per 90', 'xA per 90'], family='production', needs_ref=False),
    dict(id='D2', name='goal involvement', fn=d2_goal_involvement,
         comp=['Goals per 90', 'Assists per 90'], family='production', needs_ref=False),
    dict(id='D3', name='finishing above expectation', fn=d3_overperformance,
         comp=['Goals per 90', 'xG per 90'], family='production', needs_ref=False),
    dict(id='D4', name='defensive action volume', fn=d4_defensive_volume,
         comp=['Successful defensive actions per 90', 'Interceptions per 90'],
         family='production', needs_ref=False),
    dict(id='D5', name='progression share of passing', fn=d5_progression_share,
         comp=['Progressive passes per 90', 'Passes per 90'], family='production',
         needs_ref=False),
    dict(id='D6', name='successful passes per 90', fn=d6_successful_passes,
         comp=['Passes per 90', 'Accurate passes, %'], family='production', needs_ref=False),
    dict(id='D7', name='duels won per 90', fn=d7_duel_success,
         comp=['Duels per 90', 'Duels won, %'], family='production', needs_ref=False),
    dict(id='D8', name='goals prevented per 90', fn=d8_gk_shot_stopping,
         comp=['Prevented goals per 90'], family='production', needs_ref=False),
    dict(id='D9', name='shots faced per 90', fn=d9_gk_workload,
         comp=['Shots against per 90'], family='production', needs_ref=False),
    dict(id='D10', name='goals conceded against expectation', fn=d10_gk_goals_vs_expected,
         comp=['xG against per 90', 'Conceded goals per 90'], family='production',
         needs_ref=False),
    dict(id='E1', name='log value per 1000 minutes', fn=e1_value_per_minute,
         comp=['mv_season_end_eur', 'minutes'], family='cross-category', needs_ref=False),
    dict(id='E2', name='expected involvement per log value', fn=e2_production_per_value,
         comp=['xG per 90', 'xA per 90', 'mv_season_end_eur'], family='cross-category',
         needs_ref=False),
    dict(id='E3', name='minutes times years to 35', fn=e3_young_and_playing,
         comp=['minutes', 'age'], family='cross-category', needs_ref=False),
    dict(id='E4', name='log value times age', fn=e4_value_times_age,
         comp=['mv_season_end_eur', 'age'], family='cross-category', needs_ref=False),
]

BY_ID = {c['id']: c for c in CANDIDATES}


def applicable(cand, pos):
    """True when every component of the candidate is in that cell's approved vocabulary.

    Applicability is COMPUTED, never asserted: a candidate is defined for a position exactly when
    the position's approved input list contains all of its components.
    """
    vocab = set(M.inputs(pos, 'single'))
    return all(c in vocab for c in cand['comp'])


def build(d, pos, cand):
    """Evaluate one candidate on a frame.  Returns a Series aligned to d.index."""
    try:
        v = cand['fn'](d, pos)
    except (KeyError, ValueError, TypeError):
        return pd.Series(np.nan, index=d.index)
    v = pd.to_numeric(v, errors='coerce')
    return v.replace([np.inf, -np.inf], np.nan)
