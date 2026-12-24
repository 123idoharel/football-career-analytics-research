# -*- coding: utf-8 -*-
"""
_hprof -- the PROFESSIONAL expectation attached to each source metric, authored.

Round six asked for a professional interpretation of the sign of each relationship and for a
recommendation justified by the data.  A sign cannot be called counterintuitive without first
writing down what was expected, so the expectation is written down HERE, per metric, before the
measurement is read.  `_hsigned.py` then compares it with the observed sign.

Three expectations are possible and the third is not a hedge:

    '+'  more of this is better, so an IMPROVING trajectory should predict a rising valuation.
    '-'  less of this is better (the metric is inverted), so an improving trajectory is a FALLING
         value of the metric, and the association with the target should be negative.
    '?'  the metric measures STYLE or ROLE rather than quality, and its direction depends on the
         system the player is in.  A construction whose source metric is '?' cannot satisfy the
         interpretation condition of the decision rule, whatever its association -- which is the
         round-six instruction about volume and style trajectories, applied rather than asserted.

`DIRECTION` carries the professional reading of each possible sign, used for the per-metric prose.
"""

#  ---------------------------------------------------------------------------------------------
#  What the LEVEL of each metric means professionally, and therefore what an improving trajectory
#  in it is expected to do to a valuation.
#  ---------------------------------------------------------------------------------------------
EXPECTED = {
    #  -- goalkeeping -------------------------------------------------------------------------
    'Prevented goals per 90': (
        '+', 'shot-stopping against expectation: goals prevented relative to the quality of what '
             'he faced. It is the one goalkeeping measure that nets out the defence in front of '
             'him, so an improving trajectory is improving goalkeeping.'),
    'Save rate, %': (
        '+', 'the share of shots on target saved. Not adjusted for shot quality, so it carries '
             'some of the defence, but a rising save rate is still the primary public signal of '
             'a goalkeeper improving.'),
    'Conceded goals per 90': (
        '-', 'INVERTED: fewer conceded is better. An improving goalkeeper has a FALLING value, '
             'so the expected association with a rising valuation is negative. It is also the '
             'most team-dependent of the three.'),
    'Exits per 90': (
        '?', 'how often he leaves his line. This is a STYLE and a system property -- a high '
             'defensive line produces exits, a deep one does not -- and more is not better.'),
    #  -- defending ---------------------------------------------------------------------------
    'Interceptions per 90': (
        '+', 'reading the game: passes cut out. More is conventionally better, but the rate is '
             'strongly shaped by how much defending the team has to do.'),
    'Successful defensive actions per 90': (
        '+', 'completed defensive interventions of all kinds. The broadest defensive volume '
             'measure, and the most exposed to team context of the defensive set.'),
    'PAdj Interceptions': (
        '+', 'interceptions adjusted for the team possession share, which is the standard fix '
             'for exactly that context problem.'),
    'Defensive duels won, %': (
        '+', 'the share of defensive duels won: a rate, so volume-neutral.'),
    #  -- attacking output ---------------------------------------------------------------------
    'xG per 90': (
        '+', 'the quality of chances the player gets on the end of. The standard attacking-output '
             'measure and the one least affected by finishing luck.'),
    'xA per 90': (
        '+', 'the quality of chances the player creates for others.'),
    'Goals per 90': (
        '+', 'goals. Noisier than `xG per 90` at the same sample, but the quantity a market '
             'actually prices.'),
    'Assists per 90': (
        '+', 'assists. Noisier than `xA per 90`, and partly a property of who finishes.'),
    'Key passes per 90': (
        '+', 'passes that create a shot: creation volume rather than creation quality.'),
    'Shots per 90': (
        '+', 'shot volume. Attacking intent and position in the side, and for a forward a '
             'precondition of scoring.'),
    'Touches in box per 90': (
        '+', 'presence in the penalty area, the purest positional measure of a centre forward.'),
    'Successful attacking actions per 90': (
        '+', 'completed attacking interventions of all kinds: the attacking counterpart of the '
             'defensive-actions measure, and volume-weighted in the same way.'),
    'Progressive runs per 90': (
        '+', 'carries that move the ball meaningfully upfield. A distinct and well-priced '
             'attacking skill.'),
    #  -- passing and progression ----------------------------------------------------------------
    'Progressive passes per 90': (
        '+', 'passes that advance the ball meaningfully. More is better in nearly every system, '
             'which is what separates it from raw pass volume.'),
    'Smart passes per 90': (
        '+', 'penetrative passes that break a defensive line. Rare, deliberate and valued.'),
    'Accurate passes, %': (
        '+', 'general passing accuracy. A rate, so volume-neutral, but strongly confounded with '
             'WHERE the player passes: a defender recycling possession reads higher than a '
             'midfielder passing forward.'),
    'Accurate progressive passes, %': (
        '+', 'accuracy restricted to the progressive passes, which removes most of that '
             'confound: it is accuracy at the difficult passes rather than at all of them.'),
    'Passes per 90': (
        '?', 'pass VOLUME. A role and a system property -- a deep-lying midfielder in a '
             'possession side passes more than a better player in a direct one -- and more is '
             'not better.'),
    'Forward passes per 90': (
        '?', 'forward-pass volume. Direction of intent, but still volume, and in a goalkeeper it '
             'is close to a measure of how often his side plays long.'),
    'Average long pass length, m': (
        '?', 'the average LENGTH of long passes. This is a style descriptor with no professional '
             'ordering at all: a longer average is neither better nor worse, it is a different '
             'kind of distribution. Round six asked for exactly this to be reconsidered.'),
    #  -- duels ----------------------------------------------------------------------------------
    'Duels won, %': (
        '+', 'the share of all duels won: a broad physical-contest rate, volume-neutral.'),
    'Aerial duels won, %': (
        '+', 'the share of aerial duels won. Partly physique, which does not develop much after '
             'the early twenties, and partly timing and positioning, which do.'),
    'Offensive duels won, %': (
        '+', 'the share of offensive duels won: beating an opponent while in possession, which '
             'is the one-against-one skill a forward is priced for.'),
    #  -- the engineered aggregates ----------------------------------------------------------------
    'D2': (
        '+', 'direct goal involvement, goals plus assists per 90. The approved single-season '
             'aggregate, and the quantity a transfer market quotes first.'),
    'T1': (
        '+', 'expected involvement, xG plus xA per 90: the same question asked of chance quality '
             'rather than of outcomes, and therefore more stable at this sample.'),
}

#  The professional reading of each sign, for the prose beneath each table.
DIRECTION = {
    '+': ('a POSITIVE association means a player improving on this measure is subsequently '
          'valued higher, which is the expected direction'),
    '-': ('a NEGATIVE association means a player whose value on this inverted measure is FALLING '
          'is subsequently valued higher, which is the expected direction'),
}

#  Operators, in the words the document uses.
OPERATOR_TEXT = {
    'vs_prev': ('against the previous observed season',
                'the most recent one-step change: the cutoff season minus the season before it'),
    'vs_mean_prior': ('against the historical average',
                      'the cutoff season minus the mean of every PRIOR observed season'),
    'vs_peak': ('against the historical peak',
                'the cutoff season minus the best observed season; zero at his own peak and '
                'negative below it'),
    'slope': ('development slope',
              'the OLS slope over the observed-season index, in closed form'),
}


def expected_sign(pos, group, metric, operator):
    """The expected sign of the association between this CONSTRUCTION and the target.

    All four operators are increasing in the metric, so the expected sign of the construction is
    the expected sign of the metric itself: an improving trajectory in a '+' metric is a positive
    construction value, and the association with a rising valuation should be positive.  `vs_peak`
    is bounded above at zero rather than centred, but it is still increasing in the metric -- a
    player at his own peak scores zero and one below it scores negative -- so the expectation
    carries unchanged.
    """
    return EXPECTED.get(metric, ('?', ''))[0]


def rationale(metric):
    return EXPECTED.get(metric, ('?', 'no professional expectation is recorded for this metric'))[1]


def is_style(metric):
    return EXPECTED.get(metric, ('?', ''))[0] == '?'
