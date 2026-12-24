# -*- coding: utf-8 -*-
"""
_POOL -- THE ONE DEFINITION OF EVERY CANDIDATE FEATURE.

Every script that builds a candidate imports it from here, so that h03 (association), h04
(interactions), h09/h10 (the validity audit and the common-row re-measurement) and h11 (the
inventory) cannot drift apart. A feature definition appearing in two files was a real risk in the
first pass of Part III and this module removes it.

NO POPULATION REFERENCE ANYWHERE. Every definition is arithmetic on one player's own observed
values -- a ratio, a product, a difference or a sum. No percentile, no z-score, no cohort mean.

MIN_COV is a TRUE UNDEFINABILITY FLOOR, not a quality bar. The first pass used 0.50, which
silently deleted two professionally meaningful injury ratios sitting at 0.4799 -- and their
undefined rows are a GENUINE PROFESSIONAL ZERO (no injuries), not missing data. Coverage is a
limitation to declare against a candidate, never a reason to withhold it from the reviewer.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import mcol, metrics

MIN_COV = 0.05

def rr(a, b):
    """Ratio with a positive-denominator guard; undefined elsewhere rather than zero."""
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.where((~np.isnan(a)) & (~np.isnan(b)) & (b > 0), a / b, np.nan)


# ---------------------------------------------------------------- the pool definition
PASS = 'Passes per 90'
DUEL = 'Duels per 90'
SAA = 'Successful attacking actions per 90'
SDA = 'Successful defensive actions per 90'

SHARE_OF_PASSES = ['Forward passes per 90', 'Back passes per 90', 'Long passes per 90',
                   'Vertical passes per 90', 'Progressive passes per 90',
                   'Passes to final third per 90', 'Passes to penalty area per 90',
                   'Through passes per 90', 'Smart passes per 90', 'Key passes per 90',
                   'Crosses per 90']
SHARE_OF_DUELS = ['Offensive duels per 90', 'Defensive duels per 90', 'Aerial duels per 90']
SHARE_OF_SAA = ['Touches in box per 90', 'Dribbles per 90', 'Shots per 90',
                'Progressive runs per 90']
SHARE_OF_SDA = ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90']

VOL_EFF = [
    ('Passes per 90', 'Accurate passes, %', 'accurate passes'),
    ('Long passes per 90', 'Accurate long passes, %', 'accurate long passes'),
    ('Forward passes per 90', 'Accurate forward passes, %', 'accurate forward passes'),
    ('Vertical passes per 90', 'Accurate vertical passes, %', 'accurate vertical passes'),
    ('Progressive passes per 90', 'Accurate progressive passes, %', 'accurate progressive passes'),
    ('Passes to final third per 90', 'Accurate passes to final third, %',
     'accurate passes to final third'),
    ('Passes to penalty area per 90', 'Accurate passes to penalty area, %',
     'accurate passes to box'),
    ('Through passes per 90', 'Accurate through passes, %', 'accurate through passes'),
    ('Smart passes per 90', 'Accurate smart passes, %', 'accurate smart passes'),
    ('Crosses per 90', 'Accurate crosses, %', 'accurate crosses'),
    ('Back passes per 90', 'Accurate back passes, %', 'accurate back passes'),
    ('Dribbles per 90', 'Successful dribbles, %', 'successful dribbles'),
    ('Duels per 90', 'Duels won, %', 'duels won'),
    ('Aerial duels per 90', 'Aerial duels won, %', 'aerial duels won'),
    ('Defensive duels per 90', 'Defensive duels won, %', 'defensive duels won'),
    ('Offensive duels per 90', 'Offensive duels won, %', 'offensive duels won'),
    ('Shots per 90', 'Shots on target, %', 'shots on target'),
]

# numerator, denominator, name, the professional question it answers
RATIOS = [
    ('xG per 90', 'Shots per 90', 'chance quality', 'how good is the average chance he takes'),
    ('Goals per 90', 'xG per 90', 'finishing ratio', 'goals relative to chance quality'),
    ('xA per 90', 'Key passes per 90', 'chance quality created',
     'how good is the average chance he makes'),
    ('Shots per 90', 'Touches in box per 90', 'box decisiveness',
     'how often box presence becomes a shot'),
    ('xG per 90', 'Touches in box per 90', 'box threat density', 'danger per box touch'),
    ('Touches in box per 90', 'Received passes per 90', 'receiving location',
     'how much of what he receives is in the box'),
    ('Deep completions per 90', 'Passes to final third per 90', 'final-third penetration',
     'how much final-third play actually reaches a dangerous area'),
    ('Key passes per 90', 'Passes per 90', 'passing danger', 'how much of his passing threatens'),
    ('Dribbles per 90', 'Received passes per 90', 'carry propensity',
     'does he carry or release what he receives'),
    ('Fouls per 90', 'Duels per 90', 'foul rate per contest', 'how cleanly he contests'),
    ('Yellow cards per 90', 'Fouls per 90', 'card severity', 'how serious his fouls are'),
    ('Fouls suffered per 90', 'Dribbles per 90', 'drawn-foul rate', 'is he fouled when carrying'),
    ('Assists per 90', 'xA per 90', 'assist over-delivery', 'assists relative to chance quality'),
    ('Shot assists per 90', 'Passes to final third per 90', 'creative conversion',
     'how much final-third passing becomes a shot assist'),
    ('Accelerations per 90', 'Received passes per 90', 'burst propensity',
     'explosiveness per involvement'),
]

# same-unit differences
DIFFS = [
    ('Goals per 90', 'xG per 90', 'goals over expected', 'finishing above chance quality'),
    ('Non-penalty goals per 90', 'xG per 90', 'non-penalty goals over expected',
     'finishing above chance quality, penalties removed'),
    ('Assists per 90', 'xA per 90', 'assists over expected', 'conversion of chances created'),
]

# same-unit sums within or across a professional area
SUMS = [
    (['Goals per 90', 'Assists per 90'], 'goal involvement', 'direct contribution to goals'),
    (['xG per 90', 'xA per 90'], 'expected involvement', 'chance-level contribution to goals'),
    (['Progressive passes per 90', 'Progressive runs per 90'], 'progressive actions',
     'all ball progression, passed or carried'),
    (['Key passes per 90', 'Smart passes per 90', 'Through passes per 90'], 'incisive passes',
     'passes that break a line or create a chance'),
    (['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90'],
     'defensive interventions', 'ball-winning and blocking volume'),
    (['Crosses from left flank per 90', 'Crosses from right flank per 90'], 'flank crosses',
     'crossing volume from either flank'),
]


def build(ver, pos, d):
    """
    {name: (values, components, family, definition_text, motivation)}.
    A candidate is skipped when a component is absent from this position's approved metric set.
    """
    ms = set(metrics(ver, pos))
    out = {}

    def add(name, vals, comps, fam, defn, motiv):
        out[name] = (vals, comps, fam, defn, motiv)

    # -- S: composition shares ------------------------------------------------------
    for parent, children, tag in ((PASS, SHARE_OF_PASSES, 'passes'),
                                  (DUEL, SHARE_OF_DUELS, 'duels'),
                                  (SAA, SHARE_OF_SAA, 'attacking actions'),
                                  (SDA, SHARE_OF_SDA, 'defensive actions')):
        if parent not in ms:
            continue
        pv = mcol(d, parent)
        for c in children:
            if c not in ms:
                continue
            short = c.replace(' per 90', '').lower()
            add('S: %s share of %s' % (short, tag), rr(mcol(d, c), pv), [c, parent], 'S',
                '%s / %s' % (c, parent),
                'h02.5 subtype-parent |rho| strips the role/volume component out')

    # -- V: successful volume -------------------------------------------------------
    for v, e, nm in VOL_EFF:
        if v not in ms or e not in ms:
            continue
        add('V: %s per 90' % nm, mcol(d, v) * mcol(d, e) / 100.0, [v, e], 'V',
            '%s x %s / 100' % (v, e),
            'h02.3 volume and efficiency are not aligned, so neither alone describes the player')

    # -- R: intensity ratios --------------------------------------------------------
    for n, dn, nm, q in RATIOS:
        if n not in ms or dn not in ms:
            continue
        add('R: %s' % nm, rr(mcol(d, n), mcol(d, dn)), [n, dn], 'R',
            '%s / %s' % (n, dn), q)

    # -- D: observed minus expected -------------------------------------------------
    for a, b, nm, q in DIFFS:
        if a not in ms or b not in ms:
            continue
        add('D: %s' % nm, mcol(d, a) - mcol(d, b), [a, b], 'D', '%s - %s' % (a, b), q)

    # -- A: same-unit sums ----------------------------------------------------------
    for cols, nm, q in SUMS:
        if not all(c in ms for c in cols):
            continue
        tot = np.zeros(len(d))
        bad = np.zeros(len(d), bool)
        for c in cols:
            v = mcol(d, c)
            bad |= np.isnan(v)
            tot = tot + np.nan_to_num(v)
        tot[bad] = np.nan
        add('A: %s' % nm, tot, list(cols), 'A', ' + '.join(cols), q)

    # -- E: exposure shape ----------------------------------------------------------
    add('E: minutes per match', rr(mcol(d, 'minutes'), mcol(d, 'matches')),
        ['minutes', 'matches'], 'E', 'minutes / matches',
        'starter or substitute -- a different fact from total workload')
    ic, dy, mx = mcol(d, 'inj_count'), mcol(d, 'inj_days_out'), mcol(d, 'inj_max_days')
    add('E: mean injury length', rr(dy, ic), ['inj_days_out', 'inj_count'], 'E',
        'inj_days_out / inj_count', 'severity per episode, not total absence')
    add('E: injury concentration', rr(mx, dy), ['inj_max_days', 'inj_days_out'], 'E',
        'inj_max_days / inj_days_out', 'one long absence or many short ones')
    add('E: injuries per match', rr(ic, mcol(d, 'matches')), ['inj_count', 'matches'], 'E',
        'inj_count / matches', 'injury frequency relative to exposure')

    # -- M: economic shape ----------------------------------------------------------
    s, e2 = mcol(d, 'mv_start_eur'), mcol(d, 'mv_end_eur')
    okm = (~np.isnan(s)) & (~np.isnan(e2)) & (s > 0) & (e2 > 0)
    add('M: market-value growth (log)', np.where(okm, np.log(np.where(e2 > 0, e2, np.nan))
                                                 - np.log(np.where(s > 0, s, np.nan)), np.nan),
        ['mv_start_eur', 'mv_end_eur'], 'M', 'log(mv_end_eur) - log(mv_start_eur)',
        'Part II 5.1 within-season revaluation, scale-free without a population reference')
    add('M: market-value ratio', rr(e2, s), ['mv_start_eur', 'mv_end_eur'], 'M',
        'mv_end_eur / mv_start_eur', 'the same revaluation on a multiplicative scale')
    add('M: market-value change', e2 - s, ['mv_start_eur', 'mv_end_eur'], 'M',
        'mv_end_eur - mv_start_eur', 'absolute revaluation in euros')
    age = mcol(d, 'age')
    add('M: value per year of age', rr(e2, age), ['mv_end_eur', 'age'], 'M',
        'mv_end_eur / age', 'valuation reached relative to career stage')

    # -- T: transformations (rank-identical; the evidence for these is LINEAR readability) ---
    for f in ['mv_end_eur', 'mv_start_eur']:
        v = mcol(d, f)
        add('T: log %s' % f, np.where(v > 0, np.log(np.where(v > 0, v, np.nan)), np.nan),
            [f], 'T', 'log(%s)' % f, 'h01.4 skew ~3.4; tested for LINEAR readability only')
    return out




PAIRS = [
    ('age x club_tier', 'age', 'club_tier',
     'Part II 5.3: club strength separates outcomes 6.79x at age >= 26 against 1.98x at age <= 21'),
    ('age x league_tier', 'age', 'tier',
     'the same mechanism on the other context field; tier is binary here so the term is coarse'),
    ('age x minutes', 'age', 'minutes',
     'playing time at a young age is a different fact from playing time at 30'),
    ('age x market value', 'age', 'mv_end_eur',
     'a valuation reached young is a stronger signal than the same valuation reached late'),
    ('club_tier x minutes', 'club_tier', 'minutes',
     'minutes at a strong club are harder to win than minutes at a weak one'),
    ('club_tier x market value', 'club_tier', 'mv_end_eur',
     'valuation and environment are the two context blocks; h01 shows they are near-orthogonal'),
    ('minutes x market value', 'minutes', 'mv_end_eur',
     'exposure interacts with standing'),
    ('height x aerial duels won', 'height', 'Aerial duels won, %',
     'Part II 5.6: rho(height, aerial success) 0.42-0.50 outfield -- a measured physical mechanism'),
]
